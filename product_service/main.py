from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import SQLModel, create_engine, Session
from typing import Annotated
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from fastapi.middleware.cors import CORSMiddleware

from .models import Category, Brand, Product


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins= ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


SECRET_KEY = "my_secret_key"
ALGORITHM = "HS256"

# Database Connection
sqlite_file_name = "db.sqlite3"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="http://127.0.0.1:8001/login/")

def get_current_user_role(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        role = payload.get("role")
        user = payload.get("sub")
        if user is None or role is None:
             raise HTTPException(status_code=401, detail="Invalid token payload")
        return role
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")

def admin_only(role: str = Depends(get_current_user_role)):
    if role != "admin":
        raise HTTPException(
            status_code=403,
            detail="You are not an admin. You cannot touch this."
        )
    return True



@app.on_event("startup")
def on_startup():
    create_db_and_tables()


# CATEGORIES
# ---------------------
@app.post("/categories/", tags=["categories"], response_model=Category, dependencies=[Depends(admin_only)])
def create_category(category: Category, session: SessionDep) -> Category:
    session.add(category)
    session.commit()
    session.refresh(category)
    return category

@app.get("/categories/", tags=["categories"], response_model=list[Category])
def get_categories(session: SessionDep) -> list[Category]:
    categories = session.query(Category).all()
    return categories

@app.get("/categories/{category_id}", tags=["categories"], response_model=Category)
def get_category(category_id: int, session: SessionDep) -> type[Category]:
    category = session.get(Category, category_id)

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    return category

@app.put("/categories/{category_id}", tags=["categories"], response_model=Category, dependencies=[Depends(admin_only)])
def update_category(category_id: int, updated_category: Category, session: SessionDep) -> type[Category]:
    db_category = session.get(Category, category_id)

    if not db_category:
        raise HTTPException(status_code=404, detail="Category not found")

    db_category.name = updated_category.name
    session.add(db_category)
    session.commit()
    session.refresh(db_category)

    return db_category

@app.delete("/categories/{category_id}", tags=["categories"], dependencies=[Depends(admin_only)])
def delete_category(category_id: int, session: SessionDep):
    category = session.get(Category, category_id)

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    session.delete(category)
    session.commit()

    return {"message": "Category deleted successfully"}

# BRANDS
# ---------------------
@app.post("/brands/", tags=["brands"], response_model=Brand, dependencies=[Depends(admin_only)])
def create_brand(brand: Brand, session: SessionDep) -> Brand:
    session.add(brand)
    session.commit()
    session.refresh(brand)
    return brand

@app.get("/brands/", tags=["brands"], response_model=list[Brand])
def get_brands(session: SessionDep) -> list[Brand]:
    brands = session.query(Brand).all()
    return brands

@app.get("/brands/{brand_id}", tags=["brands"], response_model=Brand)
def get_brand(brand_id: int, session: SessionDep) -> type[Brand]:
    brand = session.get(Brand, brand_id)

    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")

    return brand

@app.put("/brands/{brand_id}", tags=["brands"], response_model=Brand, dependencies=[Depends(admin_only)])
def update_brand(brand_id: int, updated_brand: Brand, session: SessionDep) -> type[Brand]:
    db_brand = session.get(Brand, brand_id)

    if not db_brand:
        raise HTTPException(status_code=404, detail="Category not found")

    db_brand.name = updated_brand.name
    session.add(db_brand)
    session.commit()
    session.refresh(db_brand)

    return db_brand

@app.delete("/brands/{brand_id}", tags=["brands"], dependencies=[Depends(admin_only)])
def delete_brand(brand_id: int, session: SessionDep):
    brand = session.get(Brand, brand_id)

    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")

    session.delete(brand)
    session.commit()

    return {"message": "Brand deleted successfully"}

# PRODUCTS
#-------------------

@app.post("/products/", tags=["products"], response_model=Product, dependencies=[Depends(admin_only)])
def create_product(product: Product, session: SessionDep) -> Product:
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


@app.get("/products/", tags=["products"], response_model=list[Product])
def get_products(session: SessionDep) -> list[Product]:
    products = session.query(Product).all()
    return products


@app.get("/products/{product_id}", tags=["products"], response_model=Product)
def get_product(product_id: int, session: SessionDep) -> Product:
    product = session.get(Product, product_id)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return product


@app.put("/products/{product_id}", tags=["products"], response_model=Product, dependencies=[Depends(admin_only)])
def update_product(
    product_id: int,
    updated_product: Product,
    session: SessionDep
) -> Product:
    db_product = session.get(Product, product_id)

    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")

    db_product.name = updated_product.name
    db_product.price = updated_product.price
    db_product.stock = updated_product.stock
    db_product.description = updated_product.description
    db_product.category_id = updated_product.category_id
    db_product.brand_id = updated_product.brand_id

    session.add(db_product)
    session.commit()
    session.refresh(db_product)

    return db_product


@app.delete("/products/{product_id}", tags=["products"], dependencies=[Depends(admin_only)])
def delete_product(product_id: int, session: SessionDep):
    product = session.get(Product, product_id)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    session.delete(product)
    session.commit()

    return {"message": "Product deleted successfully"}
