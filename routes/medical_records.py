from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session, joinedload
from database import get_db
from security import get_current_user, require_clinical_staff, require_admin
from schemas import TokenData, MedicalRecordCreate, MedicalRecordResponse, MedicalRecordUpdate
import models


router = APIRouter(prefix="/medical-records", tags=["Medical Records"])


@router.get("/", response_model=list[MedicalRecordResponse])
def list_medical_records(
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    records = db.query(models.MedicalRecord).options(
        joinedload(models.MedicalRecord.patient),
        joinedload(models.MedicalRecord.assigned_staff)
    ).all()
    result = []
    for record in records:
          result.append({
            "id": record.id,
            "patient_id": record.patient_id,
            "assigned_staff_id": record.assigned_staff_id,
            "patient_name": record.patient.name,
            "assigned_staff_name": record.assigned_staff.name,
            "symptoms": record.symptoms,
            "clinical_notes": record.clinical_notes,
            "ailment": record.ailment,
            "treatment": record.treatment,
            "room_number": record.room_number,
            "status": record.status
        })
        
    return result


@router.get("/{record_id}", response_model=MedicalRecordResponse)
def get_medical_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    record = db.query(models.MedicalRecord).options(
        joinedload(models.MedicalRecord.patient),
        joinedload(models.MedicalRecord.assigned_staff)
    ).filter(models.MedicalRecord.id == record_id).first()
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="This medical record does not exist")
    
    return {
        "id": record.id,
        "patient_id": record.patient_id,
        "assigned_staff_id": record.assigned_staff_id,
        "patient_name": record.patient.name,
        "assigned_staff_name": record.assigned_staff.name,
        "symptoms": record.symptoms,
        "clinical_notes": record.clinical_notes,
        "ailment": record.ailment,
        "treatment": record.treatment,
        "room_number": record.room_number,
        "status": record.status
    }


@router.post("/", response_model=MedicalRecordResponse, status_code=201)
def create_medical_record(
    medical_record: MedicalRecordCreate,
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    staff = db.query(models.Staff).filter(models.Staff.id == medical_record.assigned_staff_id).first()
    patient = db.query(models.Patient).filter(models.Patient.id == medical_record.patient_id).first()
    active_admission = db.query(models.MedicalRecord).filter(models.MedicalRecord.patient_id == medical_record.patient_id).filter(models.MedicalRecord.status == "admitted").first()
    if not staff:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="This staff member does not exist")
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="This patient does not exist")
    if active_admission:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This patient is already admitted")
    if staff.role not in ["doctor", "nurse"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only clinical staff can perform this action")
    new_record = models.MedicalRecord(**medical_record.model_dump())
    db.add(new_record)
    db.commit()
    # Re-fetch with relationships loaded
    record = db.query(models.MedicalRecord).options(
        joinedload(models.MedicalRecord.patient),
        joinedload(models.MedicalRecord.assigned_staff)
        ).filter(models.MedicalRecord.id == new_record.id).first()
    return {
        "id": record.id,
        "patient_id": record.patient_id,
         "assigned_staff_id": record.assigned_staff_id,
        "patient_name": record.patient.name,
        "assigned_staff_name": record.assigned_staff.name,
        "symptoms": record.symptoms,
        "clinical_notes": record.clinical_notes,
        "ailment": record.ailment,
        "treatment": record.treatment,
        "room_number": record.room_number,
        "status": record.status
    }




@router.patch("/{record_id}", response_model=MedicalRecordResponse)
def update_medical_record(
    updated_record: MedicalRecordUpdate,
    record_id: int,
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(require_clinical_staff)
):
    record = db.query(models.MedicalRecord).filter(models.MedicalRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="This medical record does not exist")
    for attr, value in updated_record.model_dump(exclude_unset=True).items():
        setattr(record, attr, value)
    db.commit()
   # Re-fetch with relationships loaded
    record = db.query(models.MedicalRecord).options(
        joinedload(models.MedicalRecord.patient),
        joinedload(models.MedicalRecord.assigned_staff)
        ).filter(models.MedicalRecord.id == record_id).first()
    return {
        "id": record.id,
        "patient_id": record.patient_id,
         "assigned_staff_id": record.assigned_staff_id,
        "patient_name": record.patient.name,
        "assigned_staff_name": record.assigned_staff.name,
        "symptoms": record.symptoms,
        "clinical_notes": record.clinical_notes,
        "ailment": record.ailment,
        "treatment": record.treatment,
        "room_number": record.room_number,
        "status": record.status
    }

    

@router.patch("/{record_id}/discharge", response_model=MedicalRecordResponse)
def discharge_patient(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(require_clinical_staff)
):
    record = db.query(models.MedicalRecord).filter(models.MedicalRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="This medical record does not exist")
    if record.status == "discharged":
        raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST, 
        detail="This patient has already been discharged from this visit."
    )
    record.status = "discharged"
    db.commit()
      # Re-fetch with relationships loaded
    record = db.query(models.MedicalRecord).options(
        joinedload(models.MedicalRecord.patient),
        joinedload(models.MedicalRecord.assigned_staff)
        ).filter(models.MedicalRecord.id == record_id).first()
    return {
        "id": record.id,
        "patient_id": record.patient_id,
         "assigned_staff_id": record.assigned_staff_id,
        "patient_name": record.patient.name,
        "assigned_staff_name": record.assigned_staff.name,
        "symptoms": record.symptoms,
        "clinical_notes": record.clinical_notes,
        "ailment": record.ailment,
        "treatment": record.treatment,
        "room_number": record.room_number,
        "status": record.status
    }