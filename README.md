# GitHub Trending App

## About

GitHub Trending App is a backend API for browsing weekly trending repositories on GitHub.

Users can create an account, log in with a session token, fetch trending repositories, and keep a personal history of repositories they viewed.

Repository data is collected by scraping the GitHub trending page instead of using the official GitHub API.

## Features

- Register and log in
- Session token authentication
- Fetch weekly trending repositories
- Save repository history for each user
- Show history ordered by last viewed time
- Unit tests with pytest

## Technologies

- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- httpx
- BeautifulSoup
- pwdlib
- Pytest

## Installation

```bash
cd github_trending_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Database Setup

1. Start PostgreSQL:

```bash
brew services start postgresql@17
```

2. Create the database:

```bash
psql postgres
```

```sql
CREATE DATABASE github_trending_db;
\q
```

The default database URL in `database.py` is:

```text
postgresql+psycopg://ibrahim@localhost:5432/github_trending_db
```

Change the username if needed.

## Running the API

```bash
uvicorn main:app --reload
```

Open:

- API docs: http://127.0.0.1:8000/docs

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/users` | No | Create account |
| POST | `/login` | No | Login and get token |
| POST | `/logout` | Yes | Logout |
| GET | `/trending` | Yes | Get trending repositories |
| POST | `/history` | Yes | Save a repository to history |
| GET | `/history` | Yes | Get user history |

Protected routes need this header:

```text
Authorization: Bearer <token>
```

## Request Examples

### Register

```json
{
  "username": "ibrahim",
  "password": "Test12345"
}
```

### Login

```json
{
  "username": "ibrahim",
  "password": "Test12345"
}
```

### Save history

```json
{
  "owner": "microsoft",
  "repo_name": "vscode"
}
```

## Running Tests

```bash
pytest -v
```

Tests use SQLite in memory.
They do not change your PostgreSQL database.

## Project Structure

```text
github_trending_app/
├── main.py
├── routes.py
├── database.py
├── models.py
├── auth_service.py
├── session_manager.py
├── github_client.py
├── history_service.py
├── requirements.txt
├── tests/
│   ├── conftest.py
│   ├── test_session_manager.py
│   ├── test_auth_service.py
│   ├── test_github_client.py
│   └── test_history_service.py
└── README.md
```
