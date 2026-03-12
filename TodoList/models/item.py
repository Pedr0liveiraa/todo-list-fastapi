from sqlmodel import SQLModel, Field

class ItemBase(SQLModel):
    name: str
    description: str
    priority: int
    owner_id: int

class Item(ItemBase , table=True):
    id: int | None = Field(default=None, primary_key=True, index=True)
    completed: bool = Field(default=False)

class ItemCreate(SQLModel):
    name: str
    description: str
    priority: int
    model_config = {
        "json_schema_extra": {
            "examples" : [
                {
                    "name": "Ir ao mercado",
                    "description": "Comprar carne, ovos e frutas.",
                    "priority": 5
                }
            ]
        }
    }

class ItemUpdate(ItemBase):
    name: str
    description: str
    priority: int
    completed: bool