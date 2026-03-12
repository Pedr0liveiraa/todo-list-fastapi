from typing import Annotated
from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import select, Session
from starlette import status
from ..database import get_session
from ..models.user import User, PasswordRequest
from .auth import bcrypt_context, get_current_user

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

SessionDep = Annotated[Session, Depends(get_session)]
UserDep = Annotated[dict, Depends(get_current_user)]

@router.get("/get_user", status_code=status.HTTP_200_OK)
async def get_user(user: UserDep, session: SessionDep):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication Failed.")
    user_db = session.exec(select(User).filter(User.id == user.get('id'))).first()
    return user_db

@router.put("/change_password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(user: UserDep, session: SessionDep, password_request: PasswordRequest):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    elif password_request.password is None or password_request.new_password is None:
        raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE_UNAUTHORIZED, detail="Password and new password are required.")
    user_db = session.exec(select(User).filter(User.id == user.get('id'))).first()
    if not bcrypt_context.verify(password_request.password, user_db.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect Password")
    user_db.hashed_password = bcrypt_context.hash(password_request.new_password)
    session.add(user_db)
    session.commit()
    session.refresh(user_db)