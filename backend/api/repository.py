from .models import Permission, Role, Session, User, db


def initialize_database():
    db.create_all()
    for name, permissions in {
        "customer": ["browse", "order"],
        "seller": ["manage_products", "manage_orders"],
        "admin": ["manage_users", "approve_sellers"],
    }.items():
        if not db.session.get(Role, name):
            db.session.add(Role(name=name, permissions=[Permission(name=p) for p in permissions]))
    db.session.commit()


def list_users(page):
    statement = db.select(User).order_by(User.id.desc()).offset((page - 1) * 50).limit(50)
    return db.session.scalars(statement)


def get_user_for_update(user_id):
    return db.session.get(User, user_id, with_for_update=True, populate_existing=True)


def save_user_changes(user):
    if not user.active:
        db.session.execute(db.delete(Session).where(Session.user_id == user.id))
    db.session.commit()


def delete_expired_sessions(current_time):
    db.session.execute(db.delete(Session).where(Session.expires <= current_time))
    db.session.commit()
