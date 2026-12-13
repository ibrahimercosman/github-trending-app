
from auth_service import (
    get_user_by_username,
    hash_password,
    verify_password,
    create_user,
    authenticate_user
)


def test_hash_password():
    password = "Test12345"
    hashed = hash_password(password)

    assert isinstance(hashed, str)
    assert hashed != password
    assert verify_password(password, hashed)


def test_verify_password():
    hashed = hash_password("Test12345")

    assert verify_password("Test12345", hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_create_user(db):
    user = create_user(db, "test_user", "Test12345")

    assert user is not None
    assert user.id is not None
    assert user.username == "test_user"
    assert user.password_hash != "Test12345"

    saved_user = get_user_by_username(db, "test_user")

    assert saved_user is not None
    assert saved_user.id == user.id


def test_duplicate_user(db):
    create_user(db, "test_user", "Test12345")

    duplicate = create_user(db, "test_user", "AnotherPassword")

    assert duplicate is None


def test_authenticate_user(db):
    create_user(db, "test_user", "Test12345")

    user = authenticate_user(db, "test_user", "Test12345")

    assert user is not None
    assert user.username == "test_user"

    assert authenticate_user(
        db, "test_user", "WrongPassword"
    ) is None

    assert authenticate_user(
        db, "unknown_user", "Test12345"
    ) is None
