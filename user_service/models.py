from sqlmodel import SQLModel, Field

class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    password: str
    name : str = Field(max_length=40)
    email : str = Field(max_length=120)
    role : str = Field(max_length=40, default="customer")
