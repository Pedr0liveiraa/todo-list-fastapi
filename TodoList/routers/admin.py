from typing import Annotated
from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import select, Session
from starlette import status
from .auth import get_current_user
from ..database import get_session
from ..models.user import User

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
)

SessionDep = Annotated[Session, Depends(get_session)]
UserDep = Annotated[dict, Depends(get_current_user)]

@router.get("/users")
async def get_all_users(user: UserDep, session: SessionDep):
    if user is None or user.get('user_role') != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    return session.exec(select(User)).all()

@router.get("/users/{user_id}")
async def get_user_id(user: UserDep, session: SessionDep, user_id: int):
    if user is None or user.get('user_role') != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    return session.exec(select(User).where(User.id == user_id)).first()

@router.delete("/delete/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def user_delete(user: UserDep, session: SessionDep, user_id: int):
    if user is None or user.get('user_role') != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    user_db = session.exec(select(User).where(User.id == user_id)).first()
    session.delete(user_db)
    session.commit()