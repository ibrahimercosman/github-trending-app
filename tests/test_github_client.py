
import pytest
import httpx

from github_client import get_trending_repositories


VALID_HTML = """
<html>
    <body>
        <article class="Box-row">
            <h2>
                <a href="/microsoft/vscode">
                    microsoft / vscode
                </a>
            </h2>
            <a href="/microsoft/vscode/stargazers">
                160,000
            </a>
        </article>

        <article class="Box-row">
            <h2>
                <a href="/google/jax">
                    google / jax
                </a>
            </h2>
            <a href="/google/jax/stargazers">
                30,000
            </a>
        </article>
    </body>
</html>
"""


def mock_response(monkeypatch, html, status_code=200):
    response = httpx.Response(
        status_code=status_code,
        text=html,
        request=httpx.Request(
            "GET",
            "https://github.com/trending?since=weekly"
        )
    )

    monkeypatch.setattr(
        httpx,
        "get",
        lambda *args, **kwargs: response
    )


def test_get_trending_repositories(monkeypatch):
    mock_response(monkeypatch, VALID_HTML)

    results = get_trending_repositories()

    assert isinstance(results, list)
    assert len(results) == 2

    assert results[0] == {
        "owner": "microsoft",
        "repo_name": "vscode",
        "github_url": "https://github.com/microsoft/vscode",
        "stars": 160000
    }

    assert results[1]["repo_name"] == "jax"
    assert results[1]["stars"] == 30000
    assert isinstance(results[0]["stars"], int)


def test_missing_repository_link(monkeypatch):
    html = VALID_HTML + """
        <article class="Box-row">
            <h2>Invalid repository</h2>
        </article>
    """

    mock_response(monkeypatch, html)

    results = get_trending_repositories()

    assert len(results) == 2


def test_invalid_stars(monkeypatch):
    html = VALID_HTML + """
        <article class="Box-row">
            <h2>
                <a href="/test/invalid">Invalid</a>
            </h2>
            <a href="/test/invalid/stargazers">
                invalid_number
            </a>
        </article>
    """

    mock_response(monkeypatch, html)

    results = get_trending_repositories()

    assert len(results) == 2


def test_empty_trending_page(monkeypatch):
    mock_response(monkeypatch, "<html></html>")

    with pytest.raises(ValueError):
        get_trending_repositories()


def test_http_error(monkeypatch):
    mock_response(monkeypatch, "", status_code=500)

    with pytest.raises(httpx.HTTPStatusError):
        get_trending_repositories()


def test_connection_error(monkeypatch):
    def failed_request(*args, **kwargs):
        raise httpx.ConnectError("Connection failed")

    monkeypatch.setattr(httpx, "get", failed_request)

    with pytest.raises(httpx.ConnectError):
        get_trending_repositories()
