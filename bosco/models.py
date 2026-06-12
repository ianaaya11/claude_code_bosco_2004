"""Database models for Bosco 2004.

A single Member table holds auth credentials + profile fields. Welfare
programs, dues, benevolent contributions, events, and wall posts hang off it.
"""

from datetime import datetime, date

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from . import db


class Member(UserMixin, db.Model):
    __tablename__ = "members"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    full_name = db.Column(db.String(150), nullable=False)
    # Username / nickname — the display name shown on the members page.
    username = db.Column(db.String(80), unique=True, index=True)
    phone = db.Column(db.String(40), index=True)
    profession = db.Column(db.String(150))
    company = db.Column(db.String(150))
    location = db.Column(db.String(150))
    bio = db.Column(db.Text)
    photo_filename = db.Column(db.String(255))  # optional profile picture

    # Social media handles / links (all optional)
    facebook = db.Column(db.String(255))
    tiktok = db.Column(db.String(255))
    linkedin = db.Column(db.String(255))
    instagram = db.Column(db.String(255))
    x_handle = db.Column(db.String(255))
    whatsapp = db.Column(db.String(40))

    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Soft removal (after an admin removal vote passes). We keep the row so the
    # reason can be shown on the members page.
    removed = db.Column(db.Boolean, default=False, nullable=False, index=True)
    removal_reason = db.Column(db.Text)
    removed_at = db.Column(db.DateTime)

    dues = db.relationship("Dues", backref="member", lazy=True,
                           cascade="all, delete-orphan")
    contributions = db.relationship("Contribution", backref="member", lazy=True)
    wall_posts = db.relationship("WallPost", backref="author", lazy=True,
                                 cascade="all, delete-orphan")
    posts = db.relationship("MemberPost", backref="author", lazy=True,
                            cascade="all, delete-orphan",
                            order_by="MemberPost.created_at.desc()")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def display_name(self) -> str:
        """The name shown publicly: username/nickname if set, else full name."""
        return self.username or self.full_name

    @property
    def initials(self) -> str:
        parts = [p for p in self.display_name.split() if p]
        return "".join(p[0].upper() for p in parts[:2]) or "?"

    @property
    def socials(self) -> list[dict]:
        """Return display-ready social links (label, icon, href) for set handles.

        Accepts either a full URL or a bare @handle; builds a sensible href.
        """
        def handle(value: str) -> str:
            return value.lstrip("@").strip()

        def link(value: str, base: str) -> str:
            v = value.strip()
            return v if v.startswith(("http://", "https://")) else base + handle(v)

        items = []
        if self.facebook:
            items.append({"label": "Facebook", "icon": "facebook",
                          "href": link(self.facebook, "https://facebook.com/")})
        if self.instagram:
            items.append({"label": "Instagram", "icon": "instagram",
                          "href": link(self.instagram, "https://instagram.com/")})
        if self.x_handle:
            items.append({"label": "X", "icon": "twitter-x",
                          "href": link(self.x_handle, "https://x.com/")})
        if self.tiktok:
            items.append({"label": "TikTok", "icon": "tiktok",
                          "href": link(self.tiktok, "https://tiktok.com/@")})
        if self.linkedin:
            items.append({"label": "LinkedIn", "icon": "linkedin",
                          "href": link(self.linkedin, "https://linkedin.com/in/")})
        if self.whatsapp:
            digits = "".join(c for c in self.whatsapp if c.isdigit())
            items.append({"label": "WhatsApp", "icon": "whatsapp",
                          "href": f"https://wa.me/{digits}"})
        return items

    def __repr__(self):
        return f"<Member {self.email}>"


class WelfareProgram(db.Model):
    __tablename__ = "welfare_programs"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    # status: 'active' (current), 'pipeline' (future), 'completed'
    status = db.Column(db.String(20), default="pipeline", nullable=False, index=True)
    target_amount = db.Column(db.Numeric(12, 2))
    start_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<WelfareProgram {self.title} ({self.status})>"


class Dues(db.Model):
    __tablename__ = "dues"

    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey("members.id"), nullable=False)
    period = db.Column(db.String(50), nullable=False)  # e.g. "2024 Annual Dues"
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    status = db.Column(db.String(20), default="pending", nullable=False)  # pending/paid
    paystack_reference = db.Column(db.String(120), unique=True)
    paid_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Dues {self.period} {self.status}>"


class Contribution(db.Model):
    """Optional, individual benevolent contributions."""

    __tablename__ = "contributions"

    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey("members.id"), nullable=True)
    program_id = db.Column(db.Integer, db.ForeignKey("welfare_programs.id"),
                           nullable=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    note = db.Column(db.String(255))
    anonymous = db.Column(db.Boolean, default=False, nullable=False)
    status = db.Column(db.String(20), default="pending", nullable=False)
    paystack_reference = db.Column(db.String(120), unique=True)
    paid_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    program = db.relationship("WelfareProgram", backref="contributions")

    def __repr__(self):
        return f"<Contribution {self.amount} {self.status}>"


class Event(db.Model):
    """Members' activities: get-togethers, birthday parties, picnics, etc."""

    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    # type: get-together, birthday, picnic, other
    event_type = db.Column(db.String(40), default="get-together", nullable=False)
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    event_date = db.Column(db.Date)
    created_by = db.Column(db.Integer, db.ForeignKey("members.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    creator = db.relationship("Member", foreign_keys=[created_by])
    posts = db.relationship("WallPost", backref="event", lazy=True,
                            cascade="all, delete-orphan",
                            order_by="WallPost.created_at")

    @property
    def is_upcoming(self) -> bool:
        return self.event_date is not None and self.event_date >= date.today()

    def __repr__(self):
        return f"<Event {self.title}>"


class WallPost(db.Model):
    """A message members write on an event's wall."""

    __tablename__ = "wall_posts"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey("members.id"), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<WallPost by {self.member_id} on event {self.event_id}>"


class MemberPost(db.Model):
    """A member's status update: what they're doing or a word of inspiration."""

    __tablename__ = "member_posts"

    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey("members.id"), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<MemberPost by {self.member_id}>"


class RemovalProposal(db.Model):
    """An admin proposal to remove a member; other admins vote to confirm."""

    __tablename__ = "removal_proposals"

    id = db.Column(db.Integer, primary_key=True)
    target_id = db.Column(db.Integer, db.ForeignKey("members.id"), nullable=False)
    proposed_by = db.Column(db.Integer, db.ForeignKey("members.id"), nullable=False)
    reason = db.Column(db.Text, nullable=False)
    # open / executed / cancelled
    status = db.Column(db.String(20), default="open", nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    executed_at = db.Column(db.DateTime)

    target = db.relationship("Member", foreign_keys=[target_id])
    proposer = db.relationship("Member", foreign_keys=[proposed_by])
    votes = db.relationship("RemovalVote", backref="proposal", lazy=True,
                            cascade="all, delete-orphan")

    @property
    def vote_count(self) -> int:
        return len(self.votes)

    def __repr__(self):
        return f"<RemovalProposal target={self.target_id} {self.status}>"


class RemovalVote(db.Model):
    """One admin's vote on a removal proposal."""

    __tablename__ = "removal_votes"

    id = db.Column(db.Integer, primary_key=True)
    proposal_id = db.Column(db.Integer, db.ForeignKey("removal_proposals.id"),
                            nullable=False)
    admin_id = db.Column(db.Integer, db.ForeignKey("members.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("proposal_id", "admin_id", name="uq_vote_per_admin"),
    )

    def __repr__(self):
        return f"<RemovalVote proposal={self.proposal_id} admin={self.admin_id}>"
