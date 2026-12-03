# NEW FILE

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt import PyJWTError
import jwt

from app.database import get_db
from app.models.customer_model import Customer
from sqlalchemy.orm import Session

from app.auth.security import SECRET_KEY, ALGORITHM

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_customer(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
):
    try:
        print("entered in get_current_customer try blcok: , token----:", token)
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        customer_id = payload.get("sub")

        if customer_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token",
            )

        customer_id = int(customer_id)

    except (PyJWTError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
        )

    customer = db.query(Customer).filter(Customer.id == customer_id).first()

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Customer not found"
        )

    if not customer.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Customer account is inactive"
        )

    return {"customer_id": customer.id, "role": customer.role, "customer": customer}
