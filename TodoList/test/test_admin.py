from starlette import status
from .utils import *
from ..routers.admin import get_session, get_current_user

app.dependency_overrides[get_session] = override_get_session
app.dependency_overrides[get_current_user] = override_get_current_user

def test_get_all_users(test_user):
    response = client.get("/admin/users")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [
        {
            "id": 1,
            "username":"johndoetest",
            "email":"john.doe@gmail.com",
            "hashed_password":test_user.hashed_password,
            "role":"admin",
            "active":True
        }
    ]

def test_delete_user(test_user):
    response = client.delete(f"/admin/delete/1")
    response_all = client.get("/admin/users")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert response_all.json() == []