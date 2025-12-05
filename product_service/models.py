from sqlmodel import SQLModel, Field, Relationship


class Category(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)

    products: list["Product"] = Relationship(back_populates="category")

#------------------

class Brand(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)

    products: list["Product"] = Relationship(back_populates="brand")

#------------------

class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    description: str | None = None
    price: float
    stock: int = 0

    category_id: int = Field(foreign_key="category.id")
    brand_id: int = Field(foreign_key="brand.id")

    category: Category | None = Relationship(back_populates="products")
    brand: Brand | None = Relationship(back_populates="products")
