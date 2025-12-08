from fastapi import FastAPI, HTTPException, Depends
import httpx
from sqlmodel import SQLModel, create_engine, Session
from typing import Annotated
from .models import Payment
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError


app = FastAPI()

SECRET_KEY = "my_secret_key"
ALGORITHM = "HS256"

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


@app.on_event("startup")
def on_startup():
    create_db_and_tables()


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="http://127.0.0.1:8001/login/")


@app.post("/pay")
async def process_payment(payment: Payment, session: SessionDep, token: Annotated[str, Depends(oauth2_scheme)]):
    async with httpx.AsyncClient() as client:
        products = []
        for product_id in payment.product_ids:
            product_response = await client.get(f"http://127.0.0.1:8000/products/{product_id}")
            if product_response.status_code != 200:
                raise HTTPException(status_code=400, detail=f"Invalid Product: {product_id}")
            products.append(product_response.json())

        try:
            total = float(sum(float(p["price"]) for p in products))
        except (KeyError, TypeError, ValueError):
            raise HTTPException(status_code=500, detail="Product data missing valid 'price'")

    user = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    user_id = user["sub"]

    payment.user_id = user_id
    payment.total = total
    payment.status = "paid"
    session.add(payment)
    session.commit()
    session.refresh(payment)

    return {
        "status": "success",
        "message": f"Charged {total} to user {payment.user_id} for products {payment.product_ids}",
        "amount_deducted": total,
        "payment_id": payment.id,
    }
