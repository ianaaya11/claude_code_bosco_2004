"""Profiles blueprint: view and edit member profiles, optional photo upload."""

import secrets
from pathlib import Path

from flask import (
    Blueprint, abort, current_app, flash, redirect, render_template,
    request, url_for,
)
from flask_login import current_user, login_required
from PIL import Image, UnidentifiedImageError
from werkzeug.utils import secure_filename

from . import db
from .models import Member, MemberPost, RemovalProposal
from .moderation import find_offensive

profiles_bp = Blueprint("profiles", __name__, url_prefix="/profile")


def _allowed(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]


def _save_photo(file_storage, member_id: int) -> str | None:
    """Validate, downscale, and save an uploaded image. Returns the filename."""
    if not file_storage or not file_storage.filename:
        return None
    if not _allowed(file_storage.filename):
        raise ValueError("Unsupported image type. Use PNG, JPG, GIF, or WEBP.")

    ext = secure_filename(file_storage.filename).rsplit(".", 1)[-1].lower()
    fname = f"member_{member_id}_{secrets.token_hex(6)}.{ext}"
    dest = Path(current_app.config["UPLOAD_FOLDER"]) / fname

    try:
        img = Image.open(file_storage.stream)
        img.verify()  # detect corrupt/non-image
        file_storage.stream.seek(0)
        img = Image.open(file_storage.stream)
        img = img.convert("RGB") if ext in {"jpg", "jpeg"} else img
        img.thumbnail((600, 600))
        img.save(dest)
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("That file could not be read as an image.") from exc

    return fname


@profiles_bp.route("/edit", methods=["GET", "POST"])
@login_required
def edit():
    if request.method == "POST":
        current_user.full_name = request.form.get("full_name", "").strip() or current_user.full_name

        # Username / nickname — must stay unique.
        username = request.form.get("username", "").strip()
        if username and username != current_user.username:
            clash = Member.query.filter_by(username=username).first()
            if clash and clash.id != current_user.id:
                flash("That username is taken. Choose another.", "danger")
                return render_template("profile_edit.html")
        current_user.username = username or None

        current_user.phone = request.form.get("phone", "").strip()
        current_user.profession = request.form.get("profession", "").strip()
        current_user.company = request.form.get("company", "").strip()
        current_user.location = request.form.get("location", "").strip()
        current_user.bio = request.form.get("bio", "").strip()

        # Social media (all optional)
        current_user.facebook = request.form.get("facebook", "").strip()
        current_user.instagram = request.form.get("instagram", "").strip()
        current_user.x_handle = request.form.get("x_handle", "").strip()
        current_user.tiktok = request.form.get("tiktok", "").strip()
        current_user.linkedin = request.form.get("linkedin", "").strip()
        current_user.whatsapp = request.form.get("whatsapp", "").strip()

        photo = request.files.get("photo")
        if photo and photo.filename:
            try:
                fname = _save_photo(photo, current_user.id)
                if fname:
                    current_user.photo_filename = fname
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("profile_edit.html")

        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("profiles.view", member_id=current_user.id))

    return render_template("profile_edit.html")


@profiles_bp.route("/<int:member_id>")
@login_required
def view(member_id):
    member = db.session.get(Member, member_id)
    if member is None:
        abort(404)

    # Open removal proposal (if any) — admins can act on it from this page.
    proposal = None
    required_votes = 0
    already_voted = False
    if current_user.is_admin:
        proposal = RemovalProposal.query.filter_by(
            target_id=member.id, status="open"
        ).first()
        admin_count = Member.query.filter_by(is_admin=True, removed=False).count()
        required_votes = admin_count // 2 + 1  # simple majority
        if proposal:
            already_voted = any(v.admin_id == current_user.id for v in proposal.votes)

    return render_template(
        "profile_view.html",
        member=member,
        proposal=proposal,
        required_votes=required_votes,
        already_voted=already_voted,
    )


@profiles_bp.route("/post", methods=["POST"])
@login_required
def add_post():
    """Member posts a status update / word of inspiration to their own feed."""
    body = request.form.get("body", "").strip()
    # Where to return to: the news feed or the member's own profile.
    if request.form.get("next") == "feed":
        back = url_for("main.feed")
    else:
        back = url_for("profiles.view", member_id=current_user.id) + "#feed"

    if not body:
        flash("Write something to share.", "warning")
        return redirect(back)

    offensive = find_offensive(body)
    if offensive:
        flash("Your post was not accepted because it contains offensive "
              "language. Please keep it respectful.", "danger")
        return redirect(back)

    db.session.add(MemberPost(member_id=current_user.id, body=body))
    db.session.commit()
    flash("Posted to the feed.", "success")
    return redirect(back)


@profiles_bp.route("/post/<int:post_id>/delete", methods=["POST"])
@login_required
def delete_post(post_id):
    post = db.session.get(MemberPost, post_id)
    if post is None:
        abort(404)
    # Only the author or an admin may delete a post.
    if post.member_id != current_user.id and not current_user.is_admin:
        abort(403)
    owner_id = post.member_id
    db.session.delete(post)
    db.session.commit()
    if request.form.get("next") == "feed":
        return redirect(url_for("main.feed"))
    return redirect(url_for("profiles.view", member_id=owner_id) + "#feed")
