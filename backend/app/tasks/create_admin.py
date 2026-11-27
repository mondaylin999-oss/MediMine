"""Create or promote an admin: python -m app.tasks.create_admin email@example.com"""
import getpass
import sys

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import User, UserProfile

if __name__ == "__main__":
    email = sys.argv[1].lower()
    role = sys.argv[2] if len(sys.argv) > 2 else "admin"
    with SessionLocal() as db:
        u = db.scalar(select(User).where(User.email == email))
        if not u:
            pw = getpass.getpass("Password (min 10 chars): ")
            if len(pw) < 10:
                sys.exit("Password too short")
            u = User(email=email, password_hash=hash_password(pw))
            u.profile = UserProfile()
            db.add(u)
        u.role = role
        db.commit()
        print(f"{email} is now {role}")
