from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

grants = db.Table(
    "role_permissions",
    db.Column("role", db.ForeignKey("roles.name"), primary_key=True),
    db.Column("permission", db.ForeignKey("permissions.name"), primary_key=True),
)


class Permission(db.Model):
    __tablename__ = "permissions"

    name = db.Column(db.String(32), primary_key=True)


class Role(db.Model):
    __tablename__ = "roles"

    name = db.Column(db.String(16), primary_key=True)
    permissions = db.relationship(Permission, secondary=grants)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(
        db.String(254, collation="utf8mb4_bin").with_variant(db.String(254), "sqlite"),
        nullable=False,
        unique=True,
    )
    password_hash = db.Column(db.String(255), nullable=False)
    role_name = db.Column(db.ForeignKey("roles.name"), nullable=False)
    role = db.relationship(Role)
    approved = db.Column(db.Boolean, nullable=False)
    active = db.Column(db.Boolean, nullable=False, default=True)


class Session(db.Model):
    __tablename__ = "sessions"

    id = db.Column(db.String(64), primary_key=True)
    user_id = db.Column(db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    user = db.relationship(User)
    expires = db.Column(db.BigInteger, nullable=False, index=True)
