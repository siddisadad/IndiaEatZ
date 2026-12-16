from sqlalchemy.exc import IntegrityError
from .models import db, Role, Permission, Session, User


def initialize():
    db.create_all()
    for name, permissions in {
        "customer": ["browse", "order"],
        "seller": ["manage_products", "manage_orders"],
        "admin": ["manage_users", "approve_sellers"],
    }.items():
        if not db.session.get(Role, name):
            db.session.add(Role(name=name, permissions=[Permission(name=p) for p in permissions]))
    db.session.commit()


def by_email(email):
    return db.session.scalar(db.select(User).filter_by(email=email))


def insert_user(**values):
    user = User(**values)
    try:
        save(user)
    except IntegrityError:
        db.session.rollback()
        if by_email(values["email"]):
            return None
        raise
    return user


def save(record):
    db.session.add(record)
    db.session.commit()


def get_session(key):
    return db.session.get(Session, key)


def remove_session(session):
    db.session.delete(session)
    db.session.commit()


def users(page):
    return db.session.scalars(db.select(User).order_by(User.id.desc()).offset((page-1)*50).limit(50))


def lock_user(uid):
    return db.session.get(User, uid, with_for_update=True, populate_existing=True)


def update_user(user):
    if not user.active:
        db.session.execute(db.delete(Session).where(Session.user_id == user.id))
    db.session.commit()


def clean(now):
    db.session.execute(db.delete(Session).where(Session.expires <= now))
    db.session.commit()
