from sqlalchemy.exc import IntegrityError

from .models import User, db


def create_user(name, email, role_name, approved, password_hash):
    user = User(
        name=name,
        email=email,
        role_name=role_name,
        approved=approved,
        password_hash=password_hash,
    )
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        # Return a registration conflict only when the email is already used.
        existing_user_id = db.session.scalar(
            db.select(User.id).filter_by(email=email)
        )
        if existing_user_id is not None:
            return None
        raise
    return user
