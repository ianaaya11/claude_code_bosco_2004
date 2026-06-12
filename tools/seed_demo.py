"""Seed the database with a little demo data so the app isn't empty.

Creates an admin + two members, a couple of welfare programs, an event with a
wall post, and a dues entry. Safe to re-run: it skips if the admin exists.

    conda run -n wat python tools/seed_demo.py

Demo login:  admin@bosco2004.org  /  password123
"""

import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bosco import create_app, db
from bosco.models import Dues, Event, Member, WallPost, WelfareProgram


def main() -> int:
    app = create_app()
    with app.app_context():
        existing = Member.query.filter_by(email="admin@bosco2004.org").first()
        if existing:
            # Backfill the new username/social fields on the demo members so the
            # home showcase and profile pages show off the new features.
            backfill = {
                "admin@bosco2004.org": dict(username="Coordinator",
                    whatsapp="+233200000000"),
                "kwame@example.com": dict(username="KwameTheBuilder",
                    linkedin="kwame-mensah", x_handle="@kwamebuilds",
                    whatsapp="+233201111111"),
                "ama@example.com": dict(username="DocAma",
                    instagram="@docama", facebook="ama.owusu",
                    whatsapp="+233202222222"),
            }
            changed = 0
            for em, fields in backfill.items():
                m = Member.query.filter_by(email=em).first()
                if m and not m.username:
                    for k, v in fields.items():
                        setattr(m, k, v)
                    changed += 1
            db.session.commit()
            print(f"Demo data already present. Backfilled {changed} member(s).")
            return 0

        admin = Member(full_name="Bosco Admin", email="admin@bosco2004.org",
                       username="Coordinator", is_admin=True,
                       profession="Welfare Coordinator", location="Accra, Ghana",
                       whatsapp="+233200000000")
        admin.set_password("password123")

        kwame = Member(full_name="Kwame Mensah", email="kwame@example.com",
                       username="KwameTheBuilder", profession="Civil Engineer",
                       company="BuildCo", location="Kumasi, Ghana",
                       linkedin="kwame-mensah", x_handle="@kwamebuilds",
                       whatsapp="+233201111111")
        kwame.set_password("password123")

        ama = Member(full_name="Ama Owusu", email="ama@example.com",
                     username="DocAma", profession="Medical Doctor",
                     company="Korle Bu", location="Accra, Ghana",
                     instagram="@docama", facebook="ama.owusu",
                     whatsapp="+233202222222")
        ama.set_password("password123")

        db.session.add_all([admin, kwame, ama])
        db.session.flush()

        p1 = WelfareProgram(
            title="Bereavement Support Fund",
            description="Standing support for any classmate who loses an immediate family member.",
            status="active", target_amount=10000)
        p2 = WelfareProgram(
            title="Scholarship for Members' Children",
            description="A fund to support school fees for the children of members in need.",
            status="pipeline", target_amount=25000,
            start_date=date.today() + timedelta(days=60))
        db.session.add_all([p1, p2])

        event = Event(
            title="Class of 2004 — 20th Anniversary Get-together",
            event_type="get-together",
            description="Two decades on! Food, drinks, music and lots of memories.",
            location="Accra City Hotel",
            event_date=date.today() + timedelta(days=30),
            created_by=admin.id)
        db.session.add(event)
        db.session.flush()

        db.session.add(WallPost(event_id=event.id, member_id=kwame.id,
                                body="Can't wait! Counting down the days. \U0001F389"))

        db.session.add(Dues(member_id=kwame.id, period="2024 Annual Dues", amount=50))
        db.session.add(Dues(member_id=ama.id, period="2024 Annual Dues", amount=50))

        db.session.commit()
        print("Seeded demo data.")
        print("Admin login: admin@bosco2004.org / password123")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
