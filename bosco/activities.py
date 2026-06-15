"""Activities blueprint: events (get-togethers, birthdays, picnics) + the wall."""

from datetime import datetime

from flask import (
    Blueprint, abort, flash, redirect, render_template, request, url_for,
)
from flask_login import current_user, login_required

from . import db
from .models import Event, WallPost

activities_bp = Blueprint("activities", __name__, url_prefix="/activities")

EVENT_TYPES = ["get-together", "birthday", "picnic", "other"]


@activities_bp.route("/")
def index():
    events = Event.query.order_by(Event.event_date.desc().nullslast()).all()
    return render_template("activities.html", events=events)


@activities_bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    # Only admins may add new activities; members have read-only access.
    if not current_user.is_admin:
        abort(403)
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        if not title:
            flash("Give the activity a title.", "danger")
            return render_template("activity_form.html", event_types=EVENT_TYPES)

        event_type = request.form.get("event_type", "get-together")
        date_str = request.form.get("event_date", "").strip()
        event = Event(
            title=title,
            event_type=event_type if event_type in EVENT_TYPES else "other",
            description=request.form.get("description", "").strip(),
            location=request.form.get("location", "").strip(),
            event_date=datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else None,
            created_by=current_user.id,
        )
        db.session.add(event)
        db.session.commit()
        flash("Activity created.", "success")
        return redirect(url_for("activities.detail", event_id=event.id))

    return render_template("activity_form.html", event_types=EVENT_TYPES)


@activities_bp.route("/<int:event_id>")
def detail(event_id):
    event = db.session.get(Event, event_id)
    if event is None:
        abort(404)
    return render_template("activity_detail.html", event=event)


@activities_bp.route("/<int:event_id>/post", methods=["POST"])
@login_required
def post_to_wall(event_id):
    event = db.session.get(Event, event_id)
    if event is None:
        abort(404)
    body = request.form.get("body", "").strip()
    if not body:
        flash("Write something before posting.", "warning")
        return redirect(url_for("activities.detail", event_id=event_id))

    db.session.add(WallPost(event_id=event.id, member_id=current_user.id, body=body))
    db.session.commit()
    return redirect(url_for("activities.detail", event_id=event_id) + "#wall")


@activities_bp.route("/post/<int:post_id>/delete", methods=["POST"])
@login_required
def delete_post(post_id):
    post = db.session.get(WallPost, post_id)
    if post is None:
        abort(404)
    if post.member_id != current_user.id and not current_user.is_admin:
        abort(403)
    event_id = post.event_id
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for("activities.detail", event_id=event_id) + "#wall")
