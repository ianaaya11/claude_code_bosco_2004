"""Auth blueprint: register, login, logout."""

from flask import (
    Blueprint, current_app, flash, redirect, render_template, request, url_for,
)
from flask_login import current_user, login_required, login_user, logout_user

from . import db
from .models import Member

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        is_executive = bool(request.form.get("is_executive"))
        exec_code = request.form.get("executive_code", "").strip()

        errors = []
        if not full_name:
            errors.append("Full name is required.")
        if not email and not phone:
            errors.append("Provide an email or a phone number.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if password != confirm:
            errors.append("Passwords do not match.")
        if is_executive and exec_code != current_app.config["EXECUTIVE_CODE"]:
            errors.append("Invalid executive access code. Leave the executive "
                          "option unchecked if you are a regular member.")
        if email and Member.query.filter_by(email=email).first():
            errors.append("An account with that email already exists.")
        if phone and Member.query.filter_by(phone=phone).first():
            errors.append("An account with that phone number already exists.")
        if username and Member.query.filter_by(username=username).first():
            errors.append("That username is taken. Choose another.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("register.html", full_name=full_name,
                                   username=username, email=email, phone=phone,
                                   is_executive=is_executive)

        # Email is required by the schema; if a member registered with phone
        # only, synthesise a placeholder email from the phone number.
        if not email:
            email = f"{phone}@phone.bosco2004.local"

        member = Member(full_name=full_name, email=email,
                        username=username or None, phone=phone or None)
        member.set_password(password)
        # Executives (with the correct code) get admin credentials. The very
        # first member to register is always made an admin so the platform has
        # an initial administrator.
        if is_executive or Member.query.count() == 0:
            member.is_admin = True
        db.session.add(member)
        db.session.commit()
        login_user(member)
        flash("Welcome to Bosco 2004! Tip: complete your profile from the menu.", "success")
        return redirect(url_for("main.members"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip()
        password = request.form.get("password", "")
        # Allow logging in with either email or phone number.
        member = (
            Member.query.filter_by(email=identifier.lower()).first()
            or Member.query.filter_by(phone=identifier).first()
        )
        if member and member.removed:
            flash("This account has been removed from the platform.", "danger")
            return render_template("login.html")
        if member and member.check_password(password):
            login_user(member, remember=bool(request.form.get("remember")))
            flash(f"Welcome back, {member.display_name.split()[0]}!", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("main.members"))
        flash("Invalid email/phone or password.", "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))
