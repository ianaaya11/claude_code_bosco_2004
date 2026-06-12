"""Admin blueprint: vote to remove a member from the platform.

Removal needs a simple majority of admins. An admin *proposes* a removal with a
reason (which counts as their vote); other admins add their votes. When the vote
count reaches the majority threshold, the member is soft-removed and the reason
is shown on the members page.
"""

from datetime import datetime

from flask import (
    Blueprint, abort, flash, redirect, request, url_for,
)
from flask_login import current_user, login_required

from . import db
from .models import Member, RemovalProposal, RemovalVote

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _require_admin():
    if not current_user.is_admin:
        abort(403)


def _required_votes() -> int:
    admin_count = Member.query.filter_by(is_admin=True, removed=False).count()
    return admin_count // 2 + 1  # simple majority


def _maybe_execute(proposal: RemovalProposal) -> bool:
    """Soft-remove the target if the proposal has enough votes. Returns True if executed."""
    if proposal.vote_count >= _required_votes():
        target = proposal.target
        target.removed = True
        target.removal_reason = proposal.reason
        target.removed_at = datetime.utcnow()
        proposal.status = "executed"
        proposal.executed_at = datetime.utcnow()
        db.session.commit()
        return True
    return False


@admin_bp.route("/remove/propose/<int:member_id>", methods=["POST"])
@login_required
def propose_removal(member_id):
    _require_admin()
    target = db.session.get(Member, member_id)
    if target is None:
        abort(404)
    if target.id == current_user.id:
        flash("You cannot propose to remove yourself.", "warning")
        return redirect(url_for("profiles.view", member_id=member_id))
    if target.removed:
        flash("That member has already been removed.", "info")
        return redirect(url_for("profiles.view", member_id=member_id))

    reason = request.form.get("reason", "").strip()
    if not reason:
        flash("A reason is required to propose a removal.", "danger")
        return redirect(url_for("profiles.view", member_id=member_id))

    # Reuse an existing open proposal, otherwise create one.
    proposal = RemovalProposal.query.filter_by(
        target_id=target.id, status="open"
    ).first()
    if proposal is None:
        proposal = RemovalProposal(
            target_id=target.id, proposed_by=current_user.id, reason=reason
        )
        db.session.add(proposal)
        db.session.flush()

    # The proposer's action counts as their vote.
    if not any(v.admin_id == current_user.id for v in proposal.votes):
        db.session.add(RemovalVote(proposal_id=proposal.id, admin_id=current_user.id))
    db.session.commit()

    if _maybe_execute(proposal):
        flash(f"{target.display_name} has been removed from the platform.", "success")
        return redirect(url_for("main.members"))

    flash(f"Removal proposed. Votes: {proposal.vote_count}/{_required_votes()}. "
          "Other admins must vote to confirm.", "info")
    return redirect(url_for("profiles.view", member_id=member_id))


@admin_bp.route("/remove/vote/<int:proposal_id>", methods=["POST"])
@login_required
def vote_removal(proposal_id):
    _require_admin()
    proposal = db.session.get(RemovalProposal, proposal_id)
    if proposal is None or proposal.status != "open":
        abort(404)

    if not any(v.admin_id == current_user.id for v in proposal.votes):
        db.session.add(RemovalVote(proposal_id=proposal.id, admin_id=current_user.id))
        db.session.commit()

    if _maybe_execute(proposal):
        flash(f"{proposal.target.display_name} has been removed from the platform.",
              "success")
        return redirect(url_for("main.members"))

    flash(f"Vote recorded. Votes: {proposal.vote_count}/{_required_votes()}.", "info")
    return redirect(url_for("profiles.view", member_id=proposal.target_id))


@admin_bp.route("/remove/cancel/<int:proposal_id>", methods=["POST"])
@login_required
def cancel_removal(proposal_id):
    _require_admin()
    proposal = db.session.get(RemovalProposal, proposal_id)
    if proposal is None or proposal.status != "open":
        abort(404)
    proposal.status = "cancelled"
    db.session.commit()
    flash("Removal proposal cancelled.", "info")
    return redirect(url_for("profiles.view", member_id=proposal.target_id))
