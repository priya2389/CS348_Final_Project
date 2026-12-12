from flask import Blueprint, render_template
from sqlalchemy import text

from ..db import db

bp = Blueprint("main", __name__)


@bp.route("/")
def home():
    return render_template('index.html')


@bp.route("/db-check")
def db_check():
    db.session.execute(text("SELECT 1"))
    return "<p>Database connection OK</p>"
