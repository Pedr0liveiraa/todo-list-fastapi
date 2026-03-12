from sqlmodel import SQLModel, Field

class UserBase(SQLModel):
    username: str = Field(unique=True)
    email: str = Field(unique=True)
    hashed_password: str
    role: str

class User(UserBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    active: bool = Field(default=True)

class UserCreate(SQLModel, table=False):
    username: str
    email: str
    password: str
    role: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "username": "johndoe33",
                    "email": "johndoe33@email.com",
                    "password": "12345",
                    "role": "user"
                }
            ]
        }
    }

class PasswordRequest(SQLModel, table=False):
    password: str
    new_password: str