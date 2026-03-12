from datetime import timedelta, datetime, timezone
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from ..database import get_session
from ..models.token import Token
from ..models.user import User, UserCreate
from passlib.context import CryptContext
from starlette import status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from ..config import *
import jwt

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)

SessionDep = Annotated[Session, Depends(get_session)]

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def authenticate_user(username: str, password: str, session):
    #Faz a checagem da senha inputada com a senha hash no banco de dados.
    user = session.exec(select(User).where(User.username == username)).first()
    if not user:
        return False
    if not bcrypt_context.verify(password, user.hashed_password):
        return False
    return user

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=2)
    encode.update({"exp": expire}) #Pode também ser chamado de payload, o corpo do JWT.
    encoded_jwt = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM) #Geração do token de fato.
    return encoded_jwt

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get('sub')
        user_id = payload.get('id')
        role = payload.get('role')
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
        return {"username":username, "id":user_id, "user_role":role}
    except jwt.DecodeError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

@router.post("/token")
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], session: SessionDep):
    user = authenticate_user(form_data.username, form_data.password, session) #Esta linha valida se as credenciais fornecidas estão na base de dados.
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRATION_MINUTES)
    access_token = create_access_token(data={"sub":user.username, "id":user.id, "role":user.role}, expires_delta=access_token_expires)
    return Token(access_token=access_token, token_type="bearer")

@router.post("/create", status_code=status.HTTP_201_CREATED)
async def user_create_request(user_request: UserCreate, session: SessionDep):
    new_user = User(
        username=user_request.username,
        email=user_request.email,
        hashed_password=bcrypt_context.hash(user_request.password), #A senha passada para o construtor? é encriptada antes de ser enviada à base de dados.
        role=user_request.role,
        active=True
    )
    session.add(new_user)
    session.commit()