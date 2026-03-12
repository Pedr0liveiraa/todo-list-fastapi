from fastapi import FastAPI
from .database import create_db_and_tables
from .routers import auth, todos, admin, users

app = FastAPI()

create_db_and_tables()

@app.get("/")
async def health_check():
    return {"status": "ok"}

app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(users.router)
app.include_router(admin.router)