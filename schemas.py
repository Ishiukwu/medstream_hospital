from pydantic import BaseModel, EmailStr
from datetime import date
# --- NEXT OF KIN NESTED DICTIONARY SCHEMA ---
class NextOfKinSchema(BaseModel):
    name: str
    phone: str
    relationship: str

# --- STAFF SCHEMAS ---
class StaffCreate(BaseModel):
    name: str
    role: str
    email: EmailStr
    password: str

class StaffResponse(BaseModel):
    id: int
    name: str
    role: str
    email: EmailStr

    class Config:
        from_attributes = True

# --- PATIENT SCHEMAS ---
class PatientCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    address: str
    date_of_birth: date
    next_of_kin: NextOfKinSchema

class PatientResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    phone: str
    address: str
    date_of_birth: date
    next_of_kin: NextOfKinSchema

    class Config:
        from_attributes = True

# --- MEDICAL RECORD SCHEMAS ---
class MedicalRecordCreate(BaseModel):
    patient_id: int
    assigned_staff_id: int
    symptoms: str
    room_number: int

class MedicalRecordResponse(BaseModel):
    id: int
    patient_id: int
    assigned_staff_id: int
    patient_name: str | None = None
    assigned_staff_name: str | None = None 
    symptoms: str
    clinical_notes: str | None = None
    ailment: str | None = None
    treatment: str | None = None
    room_number: int
    status: str

    class Config:
        from_attributes = True

class MedicalRecordUpdate(BaseModel):
    clinical_notes: str | None = None
    ailment: str | None = None
    treatment: str | None = None


# --- TOKEN SCHEMAS ---
class TokenData(BaseModel):
    name: str
    role: str
    staff_id: int