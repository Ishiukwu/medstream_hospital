# Healthy Recovery Hospital API

A role-based hospital management REST API built with FastAPI. Designed for clinics and hospitals that need a lightweight, self-hostable backend for managing staff, patients, and medical records — with a full admission-to-discharge workflow and persistent patient history.

Built by [@ishiukwu](https://github.com/ishiukwu).

---

## Tech Stack

- **FastAPI** — API framework
- **SQLAlchemy** — ORM
- **Alembic** — Database migrations
- **PyJWT** — JSON Web Token authentication
- **bcrypt** — Password hashing
- **Pydantic** — Data validation and serialisation
- **SQLite** — Local development database (swap for PostgreSQL in production)

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/ishiukwu/healthy-recovery-hospital-api.git
cd healthy-recovery-hospital-api
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Mac/Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480
```

Generate a secure secret key with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Run database migrations

```bash
alembic upgrade head
```

### 6. Start the server

```bash
python -m uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.  
Interactive docs are at `http://localhost:8000/docs`.

A default admin account is seeded automatically on first run:

| Field    | Value                        |
|----------|------------------------------|
| Email    | admin@healthyrecovery.com    |
| Password | adminpassword123             |

Change these credentials immediately after first login.

---

## Role System

The API uses JWT-based authentication with three roles. Every protected endpoint requires a valid Bearer token obtained from `POST /login`.

| Role    | Permissions                                                                 |
|---------|-----------------------------------------------------------------------------|
| `admin` | Create and list staff. Register patients. Create medical records.           |
| `doctor`| List patients and staff. Update clinical details. Discharge patients.       |
| `nurse` | List patients and staff. Update clinical details. Discharge patients.       |

---

## API Endpoints

### Authentication

| Method | Endpoint  | Auth     | Description                        |
|--------|-----------|----------|------------------------------------|
| POST   | `/login`  | None     | Exchange credentials for JWT token |

### Staff

| Method | Endpoint   | Auth       | Description          |
|--------|------------|------------|----------------------|
| GET    | `/staff/`  | Any staff  | List all staff       |
| POST   | `/staff/`  | Admin only | Create a staff member|

### Patients

| Method | Endpoint      | Auth       | Description         |
|--------|---------------|------------|---------------------|
| GET    | `/patients/`  | Any staff  | List all patients   |
| POST   | `/patients/`  | Admin only | Register a patient  |

### Medical Records

| Method | Endpoint                        | Auth           | Description                        |
|--------|---------------------------------|----------------|------------------------------------|
| GET    | `/records/`                     | Any staff      | List all medical records           |
| GET    | `/records/{id}`                 | Any staff      | Get a single medical record        |
| POST   | `/records/`                     | Any staff      | Admit a patient                    |
| PATCH  | `/records/{id}`                 | Clinical staff | Update clinical details            |
| PATCH  | `/records/{id}/discharge`       | Clinical staff | Discharge a patient                |

---

## Key Design Decisions

**No delete endpoints.** Medical records are never deleted. Discharged records remain in the database with `status: "discharged"`. If a patient is readmitted, a new record is created and their full history is preserved.

**Readmission support.** A patient can only have one active admission at a time. Once discharged, a new medical record can be created for them on their next visit.

**Password security.** All passwords are hashed with bcrypt before storage. Plain text passwords are never saved.

**Role separation.** Admin handles intake — registering patients and staff, creating records, assigning rooms and clinical staff. Doctors and nurses handle the clinical side — updating symptoms, notes, ailment, treatment, and discharging patients.

**Assigned staff validation.** When creating a medical record, the API verifies that the assigned staff member exists and is a doctor or nurse. An admin cannot be assigned as the treating clinician.

---

## Patient Data Model

```json
{
  "name": "Jane Doe",
  "email": "jane@example.com",
  "phone": "08012345678",
  "address": "12 Adeola Street, Lagos",
  "date_of_birth": "1990-05-14",
  "next_of_kin": {
    "name": "John Doe",
    "phone": "08098765432",
    "relationship": "Spouse"
  }
}
```

---

## Medical Record Lifecycle

```
Admin registers patient
        ↓
Admin creates medical record (assigns room + clinical staff)
        ↓
Doctor/Nurse updates clinical details (notes, ailment, treatment)
        ↓
Doctor/Nurse discharges patient (status → "discharged")
        ↓
Record preserved in database permanently
        ↓
Patient readmitted? New record created, full history retained
```

---

## Future Improvements

- PostgreSQL support for production deployments
- Many-to-many staff assignments per medical record (doctor + nurse on the same case)
- Patient portal with read-only access to own records
- Audit logging — track who updated what and when
- NDPR compliance measures for Nigerian deployments
- Email notifications for admission and discharge events
- Refresh token support for longer sessions

---

## License

MIT