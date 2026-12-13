from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import httpx

from database import get_db
from auth_service import create_user, authenticate_user
from session_manager import create_session, get_user_from_token, delete_session
from github_client import get_trending_repositories
from history_service import add_history, get_history

router = APIRouter()
bearer_scheme = HTTPBearer(auto_error=False)

class UserRequest(BaseModel):
    username: str
    password: str

class HistoryRequest(BaseModel):
    owner: str
    repo_name: str    

def require_session(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)
):
    if credentials is None:
        raise HTTPException(status_code=401, detail="Missing token")

    token = credentials.credentials
    user_id = get_user_from_token(token)

    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")

    return token, user_id


@router.post("/users", status_code=201)
def register(request: UserRequest, db: Session = Depends(get_db)):
    user = create_user(db, request.username, request.password)

    if user is None:
        raise HTTPException(status_code=409, detail="Username already exists")

    return {"message": "Account created"}

@router.post("/login")    
def login(request: UserRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, request.username, request.password)

    if user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_session(user.id)
    return {"token": token}


@router.post("/logout")
def logout(session: tuple[str, int] = Depends(require_session)):
    delete_session(session[0])
    return {"message": "Logged out"}

@router.get("/trending")
def trending(session: tuple[str, int] = Depends(require_session)):
    try:
        repositories = get_trending_repositories()
        return repositories
    except (httpx.HTTPError, ValueError):
        raise HTTPException(status_code=502, detail="Failed to fetch trending repositories")


@router.post("/history")
def save_history(
    request: HistoryRequest,
    db: Session = Depends(get_db),
    session: tuple[str, int] = Depends(require_session)
):
    try:
        repositories = get_trending_repositories()
    except (httpx.HTTPError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Failed to fetch trending repositories"
        )

    for repository in repositories:
        if repository["owner"] == request.owner and repository["repo_name"] == request.repo_name:
            add_history(
                db,
                session[1],
                repository["owner"],
                repository["repo_name"],
                repository["github_url"],
                repository["stars"]
            )
            return {"message": "History updated"}

    raise HTTPException(status_code=404, detail="Repository not found")

@router.get("/history")
def history(
    db: Session = Depends(get_db),
    session: tuple[str, int] = Depends(require_session)
):
    return get_history(db, session[1])