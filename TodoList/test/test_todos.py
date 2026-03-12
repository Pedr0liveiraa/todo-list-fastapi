from sqlmodel import select
from starlette import status
from ..database import get_session
from ..routers.auth import get_current_user
from .utils import *

app.dependency_overrides[get_session] = override_get_session
app.dependency_overrides[get_current_user] = override_get_current_user

def test_read_all_authenticated(test_todo):
    response = client.get("/todos/all_items")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [{
        "id": 1,
        "name": "test_item",
        "description":"Todo item for testing.",
        "priority":3,
        "owner_id":1,
        "completed":False
    }]

def test_read_item_id(test_todo):
    response1 = client.get("/todos/1")
    response2 = client.get("/todos/99")
    assert response1.status_code == status.HTTP_200_OK
    assert response2.status_code == status.HTTP_404_NOT_FOUND

def test_create_item(test_todo):
    request_data = item_example.model_dump()
    response = client.post("/todos/create", json=request_data)
    assert response.status_code == status.HTTP_201_CREATED

def test_update_item(test_todo):
    request_data = item_example.model_dump()
    request_data.update({'completed':True})
    request_data.update({'priority':5})

    response = client.patch("/todos/update/1", json=request_data)
    response_all = client.get("/todos/all_items")

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert response_all.json() == [{
        "id": 1,
        "name": "test_item",
        "description":"Todo item for testing.",
        "priority":5,
        "owner_id":1,
        "completed":True
    }]

    model = local.exec(select(Item).where(Item.id == 1)).first()
    assert model.name == "test_item"
    assert model.description == "Todo item for testing."
    assert model.id == 1
    assert model.priority == 5
    assert model.owner_id == 1
    assert model.completed == True

def test_delete_item(test_todo):
    response = client.delete("/todos/delete/1")
    response_all = client.get("/todos/all_items")
    assert response.status_code == status.HTTP_200_OK
    assert response_all.json() == []