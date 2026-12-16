from .models import Session, User, db


def find_user_by_email(email):
    return db.session.scalar(db.select(User).filter_by(email=email))


def save_session(session):
    db.session.add(session)
    db.session.commit()


def find_session(key):
    return db.session.get(Session, key)


def delete_session(session):
    db.session.delete(session)
    db.session.commit()
