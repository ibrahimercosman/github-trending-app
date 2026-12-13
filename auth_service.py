from sqlalchemy import select
from models import User
from pwdlib import PasswordHash

def get_user_by_username(db, username: str):
    statement = select(User).where(User.username == username)
    result = db.scalars(statement)
    user = result.first()
    return user

password_hasher = PasswordHash.recommended()

def hash_password(password: str):
    return password_hasher.hash(password)
    
def verify_password(password: str, password_hash: str):   
    return password_hasher.verify(password, password_hash)

def create_user(db, username: str, password: str):
    existing_user = get_user_by_username(db, username)
    if existing_user:
        return None

    password_hash = hash_password(password)
    new_user = User(
        username=username, password_hash=password_hash
    )
    db.add(new_user)
    db.commit()
    return new_user

def authenticate_user(db, username: str, password: str):
    user = get_user_by_username(db, username)
    if not user or not verify_password(password, user.password_hash):
        return None
    return user