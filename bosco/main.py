"""Main blueprint: landing page and member directory."""

from datetime import datetime

from flask import Blueprint, render_template
from flask_login import login_required

from .models import Member, MemberPost, WelfareProgram, Event

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    member_count = Member.query.count()
    active_programs = (
        WelfareProgram.query.filter_by(status="active")
        .order_by(WelfareProgram.created_at.desc())
        .limit(3)
        .all()
    )
    upcoming_events = (
        Event.query.filter(Event.event_date.isnot(None))
        .order_by(Event.event_date.asc())
        .limit(3)
        .all()
    )
    # Members for the sliding showcase — those with a photo first.
    showcase_members = (
        Member.query.order_by(
            Member.photo_filename.is_(None), Member.created_at.desc()
        )
        .limit(20)
        .all()
    )
    return render_template(
        "index.html",
        member_count=member_count,
        active_programs=active_programs,
        upcoming_events=upcoming_events,
        showcase_members=showcase_members,
    )


@main_bp.route("/members")
@login_required
def members():
    active = (
        Member.query.filter_by(removed=False)
        .order_by(Member.full_name.asc())
        .all()
    )
    removed = (
        Member.query.filter_by(removed=True)
        .order_by(Member.removed_at.desc())
        .all()
    )
    return render_template("members.html", members=active, removed=removed)


@main_bp.route("/feed")
def feed():  # public — accessible without registration/login
    # All members' posts, newest first, excluding removed members.
    posts = (
        MemberPost.query.join(Member, MemberPost.member_id == Member.id)
        .filter(Member.removed.is_(False))
        .order_by(MemberPost.created_at.desc())
        .all()
    )
    # Right half of the feed background follows the time of day: light 6am–6pm.
    is_day = 6 <= datetime.now().hour < 18
    return render_template("feed.html", posts=posts, is_day=is_day)
