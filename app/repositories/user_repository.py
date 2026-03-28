from sqlmodel import select

from database.session import get_session
from models.user import User
from services.auth_service import hash_password, verify_password


class UserRepository:
    @staticmethod
    def get_by_username(username: str) -> User | None:
        with get_session() as session:
            return session.exec(select(User).where(User.username == username)).first()

    @staticmethod
    def get_by_id(user_id: int) -> User | None:
        with get_session() as session:
            return session.get(User, user_id)

    @staticmethod
    def verify_login(username: str, password: str) -> User | None:
        u = UserRepository.get_by_username(username.strip().lower())
        if u is None:
            return None
        if verify_password(password, u.salt, u.password_hash):
            return u
        return None

    @staticmethod
    def create_demo_user(username: str, password: str, display_name: str = "Demo learner") -> int:
        salt, ph = hash_password(password)
        with get_session() as session:
            row = User(username=username, password_hash=ph, salt=salt, display_name=display_name)
            session.add(row)
            session.commit()
            session.refresh(row)
            return row.id

    @staticmethod
    def register_new_user(username: str, password: str, display_name: str) -> tuple[int | None, str | None]:
        """
        Create a new account. Returns (user_id, None) or (None, error_message).
        Passwords are stored with PBKDF2 (see auth_service).
        """
        u = username.strip().lower()
        if len(u) < 3 or len(u) > 64:
            return None, "Username must be 3–64 characters (letters, numbers, underscore)."
        if not u.replace("_", "").isalnum():
            return None, "Username may only contain letters, numbers, and underscores."
        if len(password) < 8:
            return None, "Password must be at least 8 characters."
        if UserRepository.get_by_username(u):
            return None, "That username is already registered."
        dn = (display_name or "").strip() or u
        try:
            uid = UserRepository.create_demo_user(u, password, dn[:128])
            return uid, None
        except Exception as e:
            return None, str(e)
