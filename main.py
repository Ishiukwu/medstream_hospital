from contextlib import asynccontextmanager
from fastapi import FastAPI
from database import engine, SessionLocal
import models
from security import hash_password
from routes import auth, patients, staff, medical_records

models.Base.metadata.create_all(bind=engine)

def seed_admin_user():
    db = SessionLocal()
    try:
        admin_exists = db.query(models.Staff).filter(models.Staff.role == "admin").first()
        if not admin_exists:
            secure_password = hash_password("adminpassword123")
            default_admin = models.Staff(
                name="Chief Admin David Ofoegbu",
                email="admin@healthyrecovery.com",
                role="admin",
                hashed_password=secure_password
            )
            db.add(default_admin)
            db.commit()
            print("Database initialized: Master Admin account successfully seeded!")
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_admin_user()
    yield

app = FastAPI(title="Healthy Recovery Hospital API", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(staff.router)
app.include_router(medical_records.router)

@app.get("/")
def root():
    return {"status": "Hospital Core Operational", "mortality_rate": "0% (Guaranteed)"}