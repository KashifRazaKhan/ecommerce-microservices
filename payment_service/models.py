from sqlmodel import SQLModel, Field
from sqlalchemy import Column
from sqlalchemy.types import JSON

class Payment(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int

    product_ids: list[int] = Field(
        sa_column=Column(JSON)
    )

    total: float | None = None
    status: str | None = Field(default="paid")
