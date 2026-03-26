from sqlmodel import Session
from database.engine import engine


def get_session() -> Session:
    return Session(engine)