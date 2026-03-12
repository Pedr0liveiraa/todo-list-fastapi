from datetime import timedelta

import jwt

from .utils import *
from ..routers.auth import get_session, authenticate_user, create_access_token
from ..config import *

app.dependency_overrides[get_session] = override_get_session()

def test_authenticate_user(test_user):
    auth_func = authenticate_user("johndoetest", "test123", local)
    assert auth_func is not None
    assert auth_func == test_user

    non_user = authenticate_user("billy_gotas", "12345", local)
    assert non_user is False

    wrong_password = authenticate_user(test_user.username, "12345", local)
    assert wrong_password is False

def test_create_access_token():
    token = create_access_token(data={"sub": "johndoetest", "id": 1, "role":"user"}, expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRATION_MINUTES))
    assert token is not None

    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert payload is not None
    assert payload.get('sub') == "johndoetest"
    assert payload.get('id') == 1
    assert payload.get('role') == "user"