"""Welfare blueprint: current programs and the future pipeline."""

from datetime import datetime

from flask import (
    Blueprint, abort, flash, redirect, render_template, request, url_for,
)
from flask_login import current_user, login_required

from . import db
from .models import WelfareProgram

welfare_bp = Blueprint("welfare", __name__, url_prefix="/welfare")


def _admin_only():
    if not current_user.is_admin:
        abort(403)


@welfare_bp.route("/")
def index():
    active = (
        WelfareProgram.query.filter_by(status="active")
        .order_by(WelfareProgram.created_at.desc())
        .all()
    )
    pipeline = (
        WelfareProgram.query.filter_by(status="pipeline")
        .order_by(WelfareProgram.created_at.desc())
        .all()
    )
    completed = (
        WelfareProgram.query.filter_by(status="completed")
        .order_by(WelfareProgram.created_at.desc())
        .all()
    )
    return render_template(
        "welfare.html", active=active, pipeline=pipeline, completed=completed
    )


@welfare_bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    _admin_only()
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        status = request.form.get("status", "pipeline")
        target = request.form.get("target_amount", "").strip()
        start = request.form.get("start_date", "").strip()

        if not title or not description:
            flash("Title and description are required.", "danger")
            return render_template("welfare_form.html", program=None)

        program = WelfareProgram(
            title=title,
            description=description,
            status=status if status in {"active", "pipeline", "completed"} else "pipeline",
            target_amount=target or None,
            start_date=datetime.strptime(start, "%Y-%m-%d").date() if start else None,
        )
        db.session.add(program)
        db.session.commit()
        flash("Welfare program added.", "success")
        return redirect(url_for("welfare.index"))

    return render_template("welfare_form.html", program=None)


@welfare_bp.route("/<int:program_id>/edit", methods=["GET", "POST"])
@login_required
def edit(program_id):
    _admin_only()
    program = db.session.get(WelfareProgram, program_id)
    if program is None:
        abort(404)

    if request.method == "POST":
        program.title = request.form.get("title", "").strip() or program.title
        program.description = request.form.get("description", "").strip() or program.description
        status = request.form.get("status", program.status)
        if status in {"active", "pipeline", "completed"}:
            program.status = status
        target = request.form.get("target_amount", "").strip()
        program.target_amount = target or None
        start = request.form.get("start_date", "").strip()
        program.start_date = (
            datetime.strptime(start, "%Y-%m-%d").date() if start else None
        )
        db.session.commit()
        flash("Program updated.", "success")
        return redirect(url_for("welfare.index"))

    return render_template("welfare_form.html", program=program)
