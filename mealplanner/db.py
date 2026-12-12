from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

# Shared database handle; bound to the app in create_app().
db = SQLAlchemy()

# Postgres SQLSTATE codes for "another transaction got in the way".
_CONFLICT_CODES = {"40001", "40P01"}  # serialization_failure, deadlock_detected


def begin_serializable():
    """Start a fresh SERIALIZABLE transaction for a multi-statement write.

    Reads default to READ COMMITTED (set in Config). Writes that delete and
    re-insert rows (meal-plan slots, recipe ingredients) run SERIALIZABLE so two
    users saving the same slot or recipe at once cannot leave duplicates behind.
    """
    db.session.rollback()  # end any read-only transaction autobegun earlier in the request
    db.session.execute(text("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE"))


def is_conflict(exc):
    """True if a DB error is a serialization failure or deadlock (safe to retry)."""
    return isinstance(exc, DBAPIError) and getattr(exc.orig, "pgcode", None) in _CONFLICT_CODES
