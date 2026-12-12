import os


class Config:
    # db connection (override with the DATABASE_URL environment variable)
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "postgresql+psycopg2://pate2389@localhost:5432/cs348_db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Default isolation for every transaction; multi-step writes raise it to
    # SERIALIZABLE with db.begin_serializable().
    SQLALCHEMY_ENGINE_OPTIONS = {"isolation_level": "READ COMMITTED"}
