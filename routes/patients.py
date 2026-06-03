from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from security import require_admin, get_current_user
from schemas import TokenData
import models, schemas

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.get("/", response_model=list[schemas.PatientResponse])
def list_patients(
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    return db.query(models.Patient).all()


@router.post("/", response_model=schemas.PatientResponse, status_code=201)
def create_patient(
    patient: schemas.PatientCreate,
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(require_admin)
):
    existing = db.query(models.Patient).filter(
        models.Patient.email == patient.email
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A patient with this email already exists"
        )
    
    new_patient = models.Patient(**patient.model_dump())
    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)
    return new_patient