import bcrypt
from datetime import datetime, timedelta, timezone
import jwt
import os
from dotenv import load_dotenv
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from schemas import TokenData


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

def hash_password(password: str) -> str:
    """Takes a plain-text password and returns a secure, unreadable string hash."""
    # 1. Convert the plain text string into raw bytes (utf-8)
    password_bytes = password.encode('utf-8')
    
    # 2. Generate a random salt and hash the password
    salt = bcrypt.gensalt()
    hashed_bytes = bcrypt.hashpw(password_bytes, salt)
    
    # 3. Convert the resulting bytes back into a clean string to store in SQLite
    return hashed_bytes.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Compares a plain password against a stored string hash to see if they match."""
    # Convert both strings into raw bytes for bcrypt to compare them
    plain_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    
    # Checkpw safely verifies them and handles the 72-byte strict limit checks automatically
    return bcrypt.checkpw(plain_bytes, hashed_bytes)


def create_access_token(data: dict):
    """Generates a secure JWT wristband for a authenticated staff member."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(token: str = Depends(oauth2_scheme)) -> TokenData:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        name: str = payload.get("sub")
        role: str = payload.get("role")
        staff_id: int = payload.get("staff_id")
        
        if name is None or role is None or staff_id is None:
            raise credentials_exception
            
        return TokenData(name=name, role=role, staff_id=staff_id)
        
    except jwt.PyJWTError:
        raise credentials_exception


def require_admin(current_user: TokenData = Depends(get_current_user)) -> TokenData:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can perform this action"
        )
    return current_user


def require_clinical_staff(current_user: TokenData = Depends(get_current_user)) -> TokenData:
    if current_user.role not in ["doctor", "nurse"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only clinical staff can perform this action"
        )
    return current_user