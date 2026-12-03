# auth_service.py
# # NEW

from sqlalchemy.orm import Session

from app.models.customer_model import Customer
from app.auth.security import hash_password, verify_password, create_access_token


def register_customer(customer_data, db: Session):

    existing_customer = (
        db.query(Customer).filter(Customer.email == customer_data.email).first()
    )

    if existing_customer:
        return None

    customer = Customer(
        first_name=customer_data.first_name,
        last_name=customer_data.last_name,
        email=customer_data.email,
        password_hash=hash_password(customer_data.password),
        role="customer",
        is_active=True,
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer


def authenticate_customer(email: str, password: str, db: Session):

    customer = db.query(Customer).filter(Customer.email == email).first()

    if not customer:
        return None

    if not verify_password(password, customer.password_hash):
        return None

    if not customer.is_active:
        return None

    access_token = create_access_token(customer_id=customer.id, role=customer.role)

    return access_token
