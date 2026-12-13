
from datetime import datetime

from auth_service import create_user
from history_service import (
    get_repository,
    get_or_create_repository,
    add_history,
    get_history
)


def test_get_repository(db):
    assert get_repository(db, "microsoft", "vscode") is None

    repository = get_or_create_repository(
        db,
        "microsoft",
        "vscode",
        "https://github.com/microsoft/vscode",
        160000
    )

    db.commit()

    found = get_repository(db, "microsoft", "vscode")

    assert found is not None
    assert found.id == repository.id
    assert found.stars == 160000


def test_add_history(db):
    user = create_user(db, "test_user", "Test12345")

    history = add_history(
        db,
        user.id,
        "microsoft",
        "vscode",
        "https://github.com/microsoft/vscode",
        160000
    )

    assert history.user_id == user.id
    assert history.repository_id is not None
    assert isinstance(history.last_viewed_at, datetime)

    results = get_history(db, user.id)

    assert len(results) == 1
    assert results[0]["owner"] == "microsoft"
    assert results[0]["repo_name"] == "vscode"
    assert results[0]["stars"] == 160000


def test_update_history(db):
    user = create_user(db, "test_user", "Test12345")

    first_history = add_history(
        db,
        user.id,
        "microsoft",
        "vscode",
        "https://github.com/microsoft/vscode",
        160000
    )

    old_time = datetime(2020, 1, 1)
    first_history.last_viewed_at = old_time
    db.commit()

    updated_history = add_history(
        db,
        user.id,
        "microsoft",
        "vscode",
        "https://github.com/microsoft/vscode",
        165000
    )

    results = get_history(db, user.id)

    assert len(results) == 1
    assert results[0]["stars"] == 165000
    assert updated_history.last_viewed_at > old_time


def test_history_order(db):
    user = create_user(db, "test_user", "Test12345")

    first_history = add_history(
        db,
        user.id,
        "microsoft",
        "vscode",
        "https://github.com/microsoft/vscode",
        160000
    )

    first_history.last_viewed_at = datetime(2020, 1, 1)
    db.commit()

    add_history(
        db,
        user.id,
        "google",
        "jax",
        "https://github.com/google/jax",
        30000
    )

    results = get_history(db, user.id)

    assert len(results) == 2
    assert results[0]["repo_name"] == "jax"
    assert results[1]["repo_name"] == "vscode"


def test_user_history_isolation(db):
    user1 = create_user(db, "user1", "Test12345")
    user2 = create_user(db, "user2", "Test12345")

    add_history(
        db,
        user1.id,
        "microsoft",
        "vscode",
        "https://github.com/microsoft/vscode",
        160000
    )

    assert get_history(db, user2.id) == []

    add_history(
        db,
        user2.id,
        "google",
        "jax",
        "https://github.com/google/jax",
        30000
    )

    history1 = get_history(db, user1.id)
    history2 = get_history(db, user2.id)

    assert len(history1) == 1
    assert len(history2) == 1

    assert history1[0]["repo_name"] == "vscode"
    assert history2[0]["repo_name"] == "jax"
