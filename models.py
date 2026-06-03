from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON, Date
from sqlalchemy.orm import relationship
from database import Base

class Staff(Base):
    __tablename__ = "staff"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    role = Column(String, nullable=False)  # 'admin', 'doctor', 'nurse'
    hashed_password = Column(String, nullable=False)

    # Relationship pointing to records they manage
    records = relationship("MedicalRecord", back_populates="assigned_staff")


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, nullable=False)
    address = Column(String, nullable=False)
    date_of_birth = Column(Date, nullable=False)
    
    # Modern JSON column for your nested dictionary setup!
    next_of_kin = Column(JSON, nullable=False)

    # Relationship tracking all visits this human has ever had
    history = relationship("MedicalRecord", back_populates="patient")


class MedicalRecord(Base):
    __tablename__ = "medical_records"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    assigned_staff_id = Column(Integer, ForeignKey("staff.id"), nullable=False)
    
    # Clinical details that grow during the state transition
    symptoms = Column(Text, nullable=False)
    clinical_notes = Column(Text, nullable=True)
    ailment = Column(String, nullable=True)
    treatment = Column(Text, nullable=True)
    room_number = Column(Integer, nullable=False)
    status = Column(String, default="admitted")  # 'admitted' or 'discharged'

    # Back-populates linking everything cleanly together
    patient = relationship("Patient", back_populates="history")
    assigned_staff = relationship("Staff", back_populates="records")