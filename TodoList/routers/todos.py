from typing import Annotated
from fastapi import APIRouter, Query, HTTPException, Path, Depends
from sqlmodel import select, Session
from starlette import status
from ..database import get_session
from ..models.item import Item, ItemCreate, ItemUpdate
from .auth import get_current_user

router = APIRouter(
    prefix="/todos",
    tags=["TodosAPI"]
)

SessionDep = Annotated[Session, Depends(get_session)]
UserDep = Annotated[dict, Depends(get_current_user)]

@router.post("/create", status_code=status.HTTP_201_CREATED)
async def create_item(user: UserDep, item: ItemCreate, session: SessionDep):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")
    new_item = Item(**item.model_dump(), owner_id=user.get('id'))
    session.add(new_item)
    session.commit()

@router.get("/all_items")
async def get_all_items(user: UserDep, session: SessionDep, offset: int=0, limit: Annotated[int, Query(le=10)] = 10):
    return session.exec(select(Item).filter(Item.owner_id == user.get('id')).offset(offset).limit(limit)).all()

@router.get("/{item_id}", status_code=status.HTTP_200_OK)
async def get_item_id(user: UserDep, session: SessionDep, item_id: int = Path(gt=0)):
    item = session.exec(select(Item).where(Item.id == item_id)\
                        .where(Item.owner_id == user.get('id'))).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.patch("/update/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_item(user: UserDep, session: SessionDep, item: ItemUpdate, item_id: int = Path(gt=0)):
    item_db = session.exec(select(Item).where(Item.id == item_id).where(Item.owner_id == user.get('id'))).first()
    if not item_db:
        raise HTTPException(status_code=404, detail="Item not found")
    item_data = item.model_dump(exclude_unset=True)
    item_db.sqlmodel_update(item_data)
    session.add(item_db)
    session.commit()
    session.refresh(item_db)
    return item_db

@router.delete("/delete/{item_id}", status_code=status.HTTP_200_OK)
async def delete_item_id(user: UserDep, session: SessionDep, item_id: int = Path(gt=0)):
    item = session.exec(select(Item).where(Item.id == item_id).where(Item.owner_id == user.get('id'))).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    session.delete(item)
    session.commit()