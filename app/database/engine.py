from sqlmodel import SQLModel, create_engine
from config.settings import settings

engine = create_engine(
    settings.database_url,
    echo=False,
    pool_pre_ping=True,
    pool_recycle=3600,
)


def init_db() -> None:
    import models.execution_log  # noqa: F401
    SQLModel.metadata.create_all(engine)