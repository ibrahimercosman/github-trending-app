
import pytest

from session_manager import (
    sessions,
    create_session,
    get_user_from_token,
    delete_session
)


@pytest.fixture(autouse=True)
def clear_sessions():
    sessions.clear()
    yield
    sessions.clear()


def test_create_session():
    token = create_session(1)

    assert isinstance(token, str)
    assert len(token) > 0
    assert get_user_from_token(token) == 1


def test_invalid_token():
    assert get_user_from_token("invalid_token") is None


def test_delete_session():
    token = create_session(1)

    delete_session(token)

    assert get_user_from_token(token) is None


def test_unique_tokens():
    token1 = create_session(1)
    token2 = create_session(1)

    assert token1 != token2
    assert get_user_from_token(token1) == 1
    assert get_user_from_token(token2) == 1

    delete_session(token1)

    assert get_user_from_token(token1) is None
    assert get_user_from_token(token2) == 1
