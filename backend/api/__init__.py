import os
import time

import click
from flask import Flask, jsonify
from sqlalchemy import URL
from werkzeug.exceptions import HTTPException

from . import auth_service, repository
from .models import db
from .routes import api, limiter


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        MAX_CONTENT_LENGTH=8192,
        COOKIE_SECURE=True,
        SQLALCHEMY_ENGINE_OPTIONS={"pool_pre_ping": True, "pool_recycle": 1800},
    )
    if test_config:
        app.config.update(test_config)
    else:
        host = os.getenv("MYSQL_HOST", "127.0.0.1")
        options = {"charset": "utf8mb4"}
        if host != "127.0.0.1" and os.getenv("MYSQL_SSL") != "0":
            options.update(ssl_ca=os.environ["MYSQL_CA"], ssl_check_hostname="true")
        app.config.update(
            JWT_SECRET=os.environ["JWT_SECRET"],
            COOKIE_SECURE=os.getenv("LOCAL_HTTP") != "1",
            RATELIMIT_STORAGE_URI=os.getenv("LIMITER_URI", "memory://"),
            SQLALCHEMY_DATABASE_URI=URL.create(
                "mysql+pymysql",
                username=os.getenv("MYSQL_USER", "indiaeatz"),
                password=os.environ["MYSQL_PASSWORD"],
                host=host,
                port=int(os.getenv("MYSQL_PORT", "3307")),
                database=os.getenv("MYSQL_DATABASE", "indiaeatz"),
                query=options,
            ),
        )
    if len(app.config["JWT_SECRET"]) < 32:
        raise ValueError("JWT_SECRET must contain at least 32 random characters")
    db.init_app(app)
    limiter.init_app(app)
    app.register_blueprint(api)

    @app.errorhandler(Exception)
    def handle_error(exc):
        db.session.rollback()
        if isinstance(exc, HTTPException):
            return jsonify(error={"code": exc.code, "message": exc.description}), exc.code
        app.logger.exception("API request failed")
        return jsonify(error={"code": 500, "message": "Service unavailable."}), 500

    @app.after_request
    def headers(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    app.cli.command("init-db")(repository.initialize_database)

    @app.cli.command("clean-sessions")
    def clean_sessions():
        repository.delete_expired_sessions(int(time.time()))

    @app.cli.command("create-admin")
    @click.argument("email")
    @click.password_option()
    def admin(email, password):
        try:
            auth_service.register_user(
                {
                    "name": "Administrator",
                    "email": email,
                    "password": password,
                    "role": "admin",
                },
                bootstrap=True,
            )
        except HTTPException as exc:
            raise click.ClickException(exc.description)

    return app
