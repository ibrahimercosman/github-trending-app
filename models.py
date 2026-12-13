from sqlalchemy import Column, Integer, String, UniqueConstraint, ForeignKey, DateTime
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)

class Repository(Base):
    __table_args__ = (UniqueConstraint("owner", "repo_name"),)
    __tablename__ = "repositories"
    id = Column(Integer, primary_key=True)
    owner = Column(String, nullable=False)
    repo_name = Column(String, nullable=False)
    github_url = Column(String, nullable=False, unique=True)
    stars = Column(Integer, nullable=False)

class History(Base):
    __tablename__ = "history"
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    repository_id = Column(Integer, ForeignKey("repositories.id"), primary_key=True)
    last_viewed_at = Column(DateTime, nullable=False)