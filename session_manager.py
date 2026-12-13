import secrets

sessions = {}

def create_session(user_id):
    token = secrets.token_urlsafe(32)

    sessions[token] = user_id
    return token

def get_user_from_token(token):
    return sessions.get(token)

def delete_session(token):
    return sessions.pop(token, None)    