from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from security import require_admin, get_current_user, hash_password
from schemas import TokenData
import models, schemas

router = APIRouter(prefix="/staff", tags=["Staff"])


@router.get("/", response_model=list[schemas.StaffResponse])
def list_staff_members(
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    return db.query(models.Staff).all()

@router.post("/", response_model=schemas.StaffResponse, status_code=201)
def create_staff_member(
    staff: schemas.StaffCreate,
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(require_admin)
):
    existing = db.query(models.Staff).filter(models.Staff.email == staff.email).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A staff member with this email already exists"
        )
    
    new_staff = models.Staff(
        name=staff.name,
        role=staff.role,
        email=staff.email,
        hashed_password=hash_password(staff.password)
    )
    db.add(new_staff)
    db.commit()
    db.refresh(new_staff)
    return new_staff
