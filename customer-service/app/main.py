from fastapi import FastAPI
from app.routes.customer_routes import router as customer_router
from app.routes.auth_routes import router as auth_routes
from app.database import Base, engine
from app.models.customer_model import Customer
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 🔥 allow all (dev only)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Include customer routes
app.include_router(customer_router, prefix="/api")
app.include_router(auth_routes, prefix="/api")

# DEBUG: print actual registered routes
print("\n========== REGISTERED CUSTOMER ROUTES ==========")

for route in app.routes:
    if "/customers" in route.path:
        print("PATH:", route.path, "| METHODS:", getattr(route, "methods", None))

print("================================================\n")


@app.get("/health")
def health():
    return {"status": "Customer Service is running"}


# @app.on_event("startup")
# def startup():
#     #Base.metadata.create_all(bind=engine)
