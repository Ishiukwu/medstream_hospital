from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from database import SessionLocal
import models
from security import verify_password, create_access_token
from database import get_db

router = APIRouter(tags=["Authentication"])


@router.post("/login")
def login_staff(
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(get_db)
):
    """
    Exchanges plain-text credentials for a secure JWT access token.
    FastAPI's OAuth2PasswordRequestForm automatically looks for 'email' and 'password' fields.
    """
    # 1. Look up the staff member by their email 
    staff = db.query(models.Staff).filter(models.Staff.email == form_data.username).first()
    
    # 2. Safety Guard: If they don't exist OR the hashed password check fails...
    if not staff or not verify_password(form_data.password, staff.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. Create the token payload (the information sealed inside the wristband)
    token_payload = {
        "sub": staff.name,
        "role": staff.role,
        "staff_id": staff.id
    }
    
    # 4. Generate the token
    access_token = create_access_token(data=token_payload)
    
    # 5. Return the standard OAuth2 token response format
    return {
        "access_token": access_token, 
        "token_type": "bearer"
    }