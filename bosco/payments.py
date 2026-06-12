"""Payments blueprint: dues and optional benevolent contributions via Paystack.

Flow for any charge:
  1. Create/locate the record (Dues or Contribution) with status 'pending'.
  2. Initialize a Paystack transaction -> redirect member to hosted checkout.
  3. Paystack calls back to /payments/verify?reference=... -> we verify and
     mark the record 'paid'.

Admins can also record a payment manually (e.g. cash/bank transfer) without
Paystack, and can raise dues for members.
"""

import secrets
from datetime import datetime
from decimal import Decimal, InvalidOperation

from flask import (
    Blueprint, abort, current_app, flash, redirect, render_template,
    request, url_for,
)
from flask_login import current_user, login_required

from . import db
from .models import Contribution, Dues, Member, WelfareProgram
from .paystack import PaystackError, initialize_transaction, verify_transaction

payments_bp = Blueprint("payments", __name__, url_prefix="/payments")


def _parse_amount(raw: str) -> Decimal | None:
    try:
        amt = Decimal(raw)
    except (InvalidOperation, TypeError):
        return None
    return amt if amt > 0 else None


@payments_bp.route("/")
@login_required
def index():
    my_dues = (
        Dues.query.filter_by(member_id=current_user.id)
        .order_by(Dues.created_at.desc())
        .all()
    )
    my_contributions = (
        Contribution.query.filter_by(member_id=current_user.id)
        .order_by(Contribution.created_at.desc())
        .all()
    )
    programs = WelfareProgram.query.filter(
        WelfareProgram.status.in_(["active", "pipeline"])
    ).all()
    return render_template(
        "payments.html",
        my_dues=my_dues,
        my_contributions=my_contributions,
        programs=programs,
    )


# ---- Dues -----------------------------------------------------------------

@payments_bp.route("/dues/raise", methods=["GET", "POST"])
@login_required
def raise_dues():
    """Admin: create a dues entry for one member or all members."""
    if not current_user.is_admin:
        abort(403)

    if request.method == "POST":
        period = request.form.get("period", "").strip()
        amount = _parse_amount(request.form.get("amount", ""))
        target = request.form.get("member_id", "all")

        if not period or amount is None:
            flash("Period and a valid amount are required.", "danger")
            return render_template("dues_raise.html", members=Member.query.all())

        if target == "all":
            targets = Member.query.all()
        else:
            m = db.session.get(Member, int(target))
            targets = [m] if m else []

        for m in targets:
            db.session.add(Dues(member_id=m.id, period=period, amount=amount))
        db.session.commit()
        flash(f"Raised '{period}' dues for {len(targets)} member(s).", "success")
        return redirect(url_for("payments.index"))

    return render_template("dues_raise.html", members=Member.query.order_by(Member.full_name).all())


@payments_bp.route("/dues/<int:dues_id>/pay")
@login_required
def pay_dues(dues_id):
    dues = db.session.get(Dues, dues_id)
    if dues is None:
        abort(404)
    if dues.member_id != current_user.id:
        abort(403)
    if dues.status == "paid":
        flash("These dues are already paid.", "info")
        return redirect(url_for("payments.index"))

    reference = f"dues-{dues.id}-{secrets.token_hex(6)}"
    dues.paystack_reference = reference
    db.session.commit()

    try:
        url = initialize_transaction(
            email=current_user.email,
            amount=dues.amount,
            reference=reference,
            callback_url=url_for("payments.verify", _external=True),
            metadata={"kind": "dues", "dues_id": dues.id, "period": dues.period},
        )
    except PaystackError as exc:
        flash(str(exc), "danger")
        return redirect(url_for("payments.index"))
    return redirect(url)


@payments_bp.route("/dues/<int:dues_id>/mark-paid", methods=["POST"])
@login_required
def mark_dues_paid(dues_id):
    """Admin: record an off-platform payment (cash/bank transfer)."""
    if not current_user.is_admin:
        abort(403)
    dues = db.session.get(Dues, dues_id)
    if dues is None:
        abort(404)
    dues.status = "paid"
    dues.paid_at = datetime.utcnow()
    db.session.commit()
    flash("Dues marked as paid.", "success")
    return redirect(request.referrer or url_for("payments.index"))


# ---- Benevolent contributions (optional) ----------------------------------

@payments_bp.route("/contribute", methods=["POST"])
@login_required
def contribute():
    amount = _parse_amount(request.form.get("amount", ""))
    if amount is None:
        flash("Enter a valid contribution amount.", "danger")
        return redirect(url_for("payments.index"))

    program_id = request.form.get("program_id") or None
    note = request.form.get("note", "").strip()
    anonymous = bool(request.form.get("anonymous"))

    contribution = Contribution(
        member_id=current_user.id,
        program_id=int(program_id) if program_id else None,
        amount=amount,
        note=note,
        anonymous=anonymous,
    )
    reference = f"contrib-{secrets.token_hex(8)}"
    contribution.paystack_reference = reference
    db.session.add(contribution)
    db.session.commit()

    try:
        url = initialize_transaction(
            email=current_user.email,
            amount=amount,
            reference=reference,
            callback_url=url_for("payments.verify", _external=True),
            metadata={"kind": "contribution", "contribution_id": contribution.id},
        )
    except PaystackError as exc:
        flash(str(exc), "danger")
        return redirect(url_for("payments.index"))
    return redirect(url)


# ---- Paystack callback ----------------------------------------------------

@payments_bp.route("/verify")
@login_required
def verify():
    reference = request.args.get("reference", "")
    if not reference:
        flash("No payment reference returned.", "danger")
        return redirect(url_for("payments.index"))

    try:
        data = verify_transaction(reference)
    except PaystackError as exc:
        flash(f"Could not verify payment: {exc}", "danger")
        return redirect(url_for("payments.index"))

    succeeded = data.get("status") == "success"
    record = (
        Dues.query.filter_by(paystack_reference=reference).first()
        or Contribution.query.filter_by(paystack_reference=reference).first()
    )
    if record is None:
        flash("Payment reference not recognised.", "warning")
        return redirect(url_for("payments.index"))

    if succeeded:
        record.status = "paid"
        record.paid_at = datetime.utcnow()
        db.session.commit()
        flash("Payment successful. Thank you!", "success")
    else:
        flash("Payment was not completed.", "warning")
    return redirect(url_for("payments.index"))


# ---- Admin overview -------------------------------------------------------

@payments_bp.route("/admin")
@login_required
def admin():
    if not current_user.is_admin:
        abort(403)
    all_dues = Dues.query.order_by(Dues.created_at.desc()).all()
    all_contribs = Contribution.query.order_by(Contribution.created_at.desc()).all()
    total_paid_dues = sum(
        (d.amount for d in all_dues if d.status == "paid"), Decimal(0)
    )
    total_contribs = sum(
        (c.amount for c in all_contribs if c.status == "paid"), Decimal(0)
    )
    return render_template(
        "payments_admin.html",
        all_dues=all_dues,
        all_contribs=all_contribs,
        total_paid_dues=total_paid_dues,
        total_contribs=total_contribs,
    )
