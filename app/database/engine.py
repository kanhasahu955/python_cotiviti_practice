from sqlalchemy import inspect, text
from sqlmodel import SQLModel, create_engine

from config.settings import settings

engine = create_engine(
    settings.database_url,
    echo=False,
    pool_pre_ping=True,
    pool_recycle=3600,
)


def _col_exists(conn, table: str, column: str) -> bool:
    r = conn.execute(
        text(
            """
            SELECT COUNT(*) FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = :t AND COLUMN_NAME = :c
            """
        ),
        {"t": table, "c": column},
    )
    return (r.scalar() or 0) > 0


def _ensure_screenshot_columns_mysql() -> None:
    with engine.begin() as conn:
        if conn.dialect.name != "mysql":
            return
        if not _col_exists(conn, "execution_logs", "screenshot_blob"):
            conn.execute(text("ALTER TABLE execution_logs ADD COLUMN screenshot_blob LONGBLOB NULL"))
        if not _col_exists(conn, "execution_logs", "screenshot_url"):
            conn.execute(text("ALTER TABLE execution_logs ADD COLUMN screenshot_url VARCHAR(1024) NULL"))


def _ensure_longtext_columns_mysql() -> None:
    with engine.begin() as conn:
        if conn.dialect.name != "mysql":
            return
        mods = [
            ("source_code", "LONGTEXT NOT NULL"),
            ("stdin_input", "LONGTEXT NULL"),
            ("stdout_output", "LONGTEXT NULL"),
            ("stderr_output", "LONGTEXT NULL"),
            ("final_output", "LONGTEXT NULL"),
            ("file_path", "LONGTEXT NULL"),
            ("log_message", "LONGTEXT NULL"),
        ]
        for col, ddl in mods:
            conn.execute(text(f"ALTER TABLE execution_logs MODIFY COLUMN {col} {ddl}"))


def _ensure_execution_context_columns_mysql() -> None:
    with engine.begin() as conn:
        if conn.dialect.name != "mysql":
            return
        cols = [
            ("practice_set_id", "INT NULL"),
            ("workspace_file_id", "INT NULL"),
            ("code_kind", "VARCHAR(50) NULL"),
        ]
        for col, ddl in cols:
            if not _col_exists(conn, "execution_logs", col):
                conn.execute(text(f"ALTER TABLE execution_logs ADD COLUMN {col} {ddl}"))


def _migrate_user_scope_mysql() -> None:
    """Add user_id to workspace + execution logs; fix workspace unique key."""
    with engine.begin() as conn:
        if conn.dialect.name != "mysql":
            return
        if _col_exists(conn, "workspace_nodes", "user_id"):
            pass
        else:
            conn.execute(text("ALTER TABLE workspace_nodes ADD COLUMN user_id INT NULL"))
            conn.execute(text("UPDATE workspace_nodes SET user_id = 1 WHERE user_id IS NULL"))
            conn.execute(text("ALTER TABLE workspace_nodes MODIFY COLUMN user_id INT NOT NULL"))

        if not _col_exists(conn, "execution_logs", "user_id"):
            conn.execute(text("ALTER TABLE execution_logs ADD COLUMN user_id INT NULL"))
            conn.execute(text("UPDATE execution_logs SET user_id = 1 WHERE user_id IS NULL"))
            conn.execute(text("ALTER TABLE execution_logs MODIFY COLUMN user_id INT NOT NULL"))

        # Replace legacy unique (practice_set, path) with (user, practice_set, path)
        try:
            conn.execute(text("ALTER TABLE workspace_nodes DROP INDEX uq_ws_path"))
        except Exception:
            pass
        try:
            conn.execute(
                text(
                    "ALTER TABLE workspace_nodes ADD CONSTRAINT uq_ws_user_path "
                    "UNIQUE (user_id, practice_set_id, materialized_path)"
                )
            )
        except Exception:
            pass


def _ensure_problem_extended_columns() -> None:
    """Add user_id, sample_input, sample_output to problems (SQLite + MySQL)."""
    try:
        insp = inspect(engine)
        cols = {c["name"] for c in insp.get_columns("problems")}
    except Exception:
        return
    with engine.begin() as conn:
        dialect = conn.dialect.name
        if "user_id" not in cols:
            if dialect == "sqlite":
                conn.execute(text("ALTER TABLE problems ADD COLUMN user_id INTEGER NULL"))
            else:
                conn.execute(text("ALTER TABLE problems ADD COLUMN user_id INT NULL"))
        if "sample_input" not in cols:
            if dialect == "sqlite":
                conn.execute(text("ALTER TABLE problems ADD COLUMN sample_input TEXT NULL"))
            else:
                conn.execute(text("ALTER TABLE problems ADD COLUMN sample_input LONGTEXT NULL"))
        if "sample_output" not in cols:
            if dialect == "sqlite":
                conn.execute(text("ALTER TABLE problems ADD COLUMN sample_output TEXT NULL"))
            else:
                conn.execute(text("ALTER TABLE problems ADD COLUMN sample_output LONGTEXT NULL"))


def init_db() -> None:
    import models.execution_log  # noqa: F401
    import models.interview_verification  # noqa: F401
    import models.practice_set  # noqa: F401
    import models.problem  # noqa: F401
    import models.user  # noqa: F401
    import models.workspace_node  # noqa: F401

    SQLModel.metadata.create_all(engine)
    _ensure_problem_extended_columns()
    _ensure_screenshot_columns_mysql()
    _ensure_longtext_columns_mysql()
    _ensure_execution_context_columns_mysql()

    from database.seed import seed_demo_user, seed_practice_sets, seed_problem_sample_io, seed_problems

    seed_demo_user()
    _migrate_user_scope_mysql()
    seed_practice_sets()
    seed_problems()
    seed_problem_sample_io()
