from sqlmodel import SQLModel, create_engine, StaticPool, Session, text
from fastapi.testclient import TestClient
from ..models.item import ItemBase, Item
from ..models.user import User
from ..routers.auth import bcrypt_context
from ..main import app
import pytest

sqlite_database_url = "sqlite:///testdb.db"

engine = create_engine(
    sqlite_database_url,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

local = Session(bind=engine)

SQLModel.metadata.create_all(engine)

def override_get_session():
    with Session(engine) as session:
        yield session

def override_get_current_user():
    return {"username":"johndoetest","id":1,"user_role":"admin"}

item_example = ItemBase(
    name='test_item',
    description='Todo item for testing.',
    priority=3,
    owner_id=1
)

client = TestClient(app)

@pytest.fixture
def test_todo():
    item = Item(
        id = 1,
        name='test_item',
        description='Todo item for testing.',
        priority=3,
        owner_id=1,
        completed=False
    )
    db = local
    db.add(item)
    db.commit()
    yield item
    with engine.connect() as conn:
        conn.execute(text("DELETE FROM item;"))
        conn.commit()

@pytest.fixture
def test_user():
    user = User(
        id = 1,
        username = "johndoetest",
        email = "john.doe@gmail.com",
        hashed_password = bcrypt_context.hash("test123"),
        role = "admin",
        active = True
    )
    db = local
    db.add(user)
    db.commit()
    yield user
    with engine.connect() as conn:
        conn.execute(text("DELETE FROM user;"))
        conn.commit()