"""SQLAlchemy models for the mock IT admin panel."""

from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    department = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="active")
    license_type = db.Column(db.String(50), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()


def seed_users_if_empty() -> None:
    """Insert five demo users when the database has no rows."""
    if User.query.count() > 0:
        return

    from werkzeug.security import generate_password_hash

    placeholder_hash = generate_password_hash("DemoSeedPassword!")

    seeds = [
        {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@company.com",
            "department": "Engineering",
            "role": "Employee",
            "status": "active",
            "license_type": "Pro",
        },
        {
            "first_name": "Jane",
            "last_name": "Smith",
            "email": "jane.smith@company.com",
            "department": "Sales",
            "role": "Manager",
            "status": "active",
            "license_type": "Basic",
        },
        {
            "first_name": "Bob",
            "last_name": "Wilson",
            "email": "bob.wilson@company.com",
            "department": "IT",
            "role": "Employee",
            "status": "active",
            "license_type": None,
        },
        {
            "first_name": "Alice",
            "last_name": "Johnson",
            "email": "alice.johnson@company.com",
            "department": "HR",
            "role": "Employee",
            "status": "disabled",
            "license_type": "Pro",
        },
        {
            "first_name": "Charlie",
            "last_name": "Brown",
            "email": "charlie.brown@company.com",
            "department": "Marketing",
            "role": "Admin",
            "status": "active",
            "license_type": "Enterprise",
        },
    ]

    for row in seeds:
        db.session.add(
            User(
                first_name=row["first_name"],
                last_name=row["last_name"],
                email=row["email"],
                department=row["department"],
                role=row["role"],
                status=row["status"],
                license_type=row["license_type"],
                password_hash=placeholder_hash,
            )
        )
    db.session.commit()
