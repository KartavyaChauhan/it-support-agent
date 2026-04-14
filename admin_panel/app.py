"""Mock IT admin panel — Flask app."""

import os
import secrets
from functools import wraps

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from models import User, db, seed_users_if_empty

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

basedir = os.path.abspath(os.path.dirname(__file__))
instance_path = os.path.join(basedir, "instance")
os.makedirs(instance_path, exist_ok=True)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "sqlite:///" + os.path.join(instance_path, "it_admin.db").replace("\\", "/")
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Please log in to continue.", "error")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def random_password() -> str:
    return secrets.token_urlsafe(12)


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["logged_in"] = True
            session["admin_username"] = username
            flash("Login successful. Welcome to the IT Admin Panel.", "success")
            nxt = request.args.get("next") or ""
            if nxt.startswith("/") and not nxt.startswith("//"):
                return redirect(nxt)
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "error")

    return render_template("login.html")


@app.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    users = User.query.all()
    total = len(users)
    active = sum(1 for u in users if u.status == "active")
    disabled = sum(1 for u in users if u.status == "disabled")
    with_license = sum(1 for u in users if u.license_type)

    return render_template(
        "dashboard.html",
        total_users=total,
        active_users=active,
        disabled_users=disabled,
        users_with_licenses=with_license,
    )


@app.route("/users")
@login_required
def users_list():
    q = (request.args.get("search") or "").strip().lower()
    query = User.query.order_by(User.email)
    if q:
        query = query.filter(db.func.lower(User.email).contains(q))
    users = query.all()
    return render_template("users.html", users=users, search=request.args.get("search") or "")


@app.route("/user/<int:user_id>")
@login_required
def user_detail(user_id: int):
    user = User.query.get_or_404(user_id)
    return render_template("user_detail.html", user=user)


@app.route("/user/<int:user_id>/reset-password", methods=["POST"])
@login_required
def reset_password(user_id: int):
    user = User.query.get_or_404(user_id)
    new_pw = random_password()
    user.password_hash = generate_password_hash(new_pw)
    db.session.commit()
    flash(
        f"Password for {user.email} has been reset. New password: {new_pw}",
        "success",
    )
    return redirect(url_for("user_detail", user_id=user_id))


@app.route("/user/<int:user_id>/disable", methods=["POST"])
@login_required
def disable_user(user_id: int):
    user = User.query.get_or_404(user_id)
    if user.status == "disabled":
        flash("Account is already disabled.", "error")
    else:
        user.status = "disabled"
        db.session.commit()
        flash(
            f"Success: The account for {user.email} is now disabled. "
            f"They cannot use the account until it is enabled again.",
            "success",
        )
    return redirect(url_for("user_detail", user_id=user_id))


@app.route("/user/<int:user_id>/enable", methods=["POST"])
@login_required
def enable_user(user_id: int):
    user = User.query.get_or_404(user_id)
    if user.status == "active":
        flash("Account is already active.", "error")
    else:
        user.status = "active"
        db.session.commit()
        flash(
            f"Success: The account for {user.email} is now active and can be used again.",
            "success",
        )
    return redirect(url_for("user_detail", user_id=user_id))


@app.route("/user/<int:user_id>/assign-license", methods=["POST"])
@login_required
def assign_license(user_id: int):
    user = User.query.get_or_404(user_id)
    license_type = (request.form.get("license_type") or "").strip()
    allowed = {"Basic", "Pro", "Enterprise"}
    if license_type not in allowed:
        flash("Invalid license type selected.", "error")
        return redirect(url_for("user_detail", user_id=user_id))

    user.license_type = license_type
    db.session.commit()
    flash(
        f"Success: License type {license_type} has been assigned to {user.email}.",
        "success",
    )
    return redirect(url_for("user_detail", user_id=user_id))


@app.route("/create-user", methods=["GET", "POST"])
@login_required
def create_user():
    if request.method == "POST":
        first_name = (request.form.get("first_name") or "").strip()
        last_name = (request.form.get("last_name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        department = (request.form.get("department") or "").strip()
        role = (request.form.get("role") or "").strip()
        allowed_departments = {"IT", "Engineering", "Sales", "HR", "Marketing"}
        allowed_roles = {"Employee", "Manager", "Admin"}

        if not all([first_name, last_name, email, department, role]):
            flash("All fields are required.", "error")
            return render_template("create_user.html")

        if department not in allowed_departments or role not in allowed_roles:
            flash("Invalid department or role selected.", "error")
            return render_template("create_user.html")

        existing = User.query.filter(db.func.lower(User.email) == email.lower()).first()
        if existing:
            flash(f"A user with email {email} already exists.", "error")
            return render_template("create_user.html")

        new_pw = random_password()
        user = User(
            first_name=first_name,
            last_name=last_name,
            email=email,
            department=department,
            role=role,
            status="active",
            license_type=None,
            password_hash=generate_password_hash(new_pw),
        )
        db.session.add(user)
        db.session.commit()
        flash(
            f"User {email} created successfully. Temporary password: {new_pw}",
            "success",
        )
        return redirect(url_for("user_detail", user_id=user.id))

    return render_template("create_user.html")


@app.route("/")
def index():
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


with app.app_context():
    db.create_all()
    seed_users_if_empty()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
