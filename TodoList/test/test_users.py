from ..routers.users import get_session, get_current_user
from ..models.user import PasswordRequest
from starlette import status
from .utils import *

app.dependency_overrides[get_session] = override_get_session
app.dependency_overrides[get_current_user] = override_get_current_user

password_example = PasswordRequest(
    password="test123",
    new_password="teste",
)

def test_get_user():
    response = client.get("/users/get_user")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() is None

def test_change_password(test_user):
    responde = client.put("/users/change_password", json=password_example.model_dump())
    response_all = client.get("/admin/users")
    assert responde.status_code == status.HTTP_204_NO_CONTENT
    assert response_all.json() == [
        {
            "id": 1,
            "username":"johndoetest",
            "email":"john.doe@gmail.com",
            "hashed_password":test_user.hashed_password,
            "role":"admin",
            "active":True
        }
    ]
    assert bcrypt_context.verify(password_example.new_password, test_user.hashed_password)