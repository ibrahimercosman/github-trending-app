from sqlalchemy import select
from models import Repository, History
from datetime import datetime

def get_repository(db, owner, repo_name):
    statement = select(Repository).where(
        Repository.owner == owner,
        Repository.repo_name == repo_name,
    )
    repository = db.scalars(statement).first()
    return repository

def get_or_create_repository(db, owner, repo_name, github_url, stars):
    repository = get_repository(db, owner, repo_name)
    if not repository:
        repository = Repository(owner=owner, repo_name=repo_name, github_url=github_url, stars=stars)
        db.add(repository)
    else:
        repository.stars = stars
    return repository

def add_history(db, user_id, owner, repo_name, github_url, stars):
    repository = get_or_create_repository(db, owner, repo_name, github_url, stars)
    db.flush()
    statement = select(History).where(
        History.user_id == user_id,
        History.repository_id == repository.id,
    )
    history = db.scalars(statement).first()
    now = datetime.now()
    if not history:
        history = History(user_id=user_id, repository_id=repository.id, last_viewed_at=now)
        db.add(history)
    else:
        history.last_viewed_at = now

    db.commit()
    return history

def get_history(db, user_id):
    statement = select(Repository, History).join(
        History, Repository.id == History.repository_id
    ).where(
        History.user_id == user_id
    ).order_by(
        History.last_viewed_at.desc()
    )
    rows = db.execute(statement).all()

    results = []
    for repository, history in rows:
        results.append({
            "owner": repository.owner,
            "repo_name": repository.repo_name,
            "github_url": repository.github_url,
            "stars": repository.stars,
            "last_viewed_at": history.last_viewed_at,
        })
    return results