# Hospital Management System (HMS)
A role‑based web application for managing hospital operations.  
The system provides separate dashboards and workflows for **Admin**, **Doctor**, and **Patient** users, replacing manual registers with a unified digital platform.

## Tech Stack

- **Backend:** Flask
- **Database:** SQLite (via SQLAlchemy ORM)
- **Auth:** Flask‑Login, Flask‑Bcrypt
- **Forms & Validation:** Flask‑WTF, WTForms
- **Frontend:** Jinja2 templates, Bootstrap 5 (CDN)
- **Language:** Python 3.12

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/siddharthbhadaureya/HMS-Hospital/
cd HMS-Hospital
```

### 2. Create and activate a virtual environment (recommended)

```bash
python -m venv venv
```
Windows
```bash
venv\Scripts\activate
```
macOS/Linux
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Database Setup and Admin Creation

The database is created programmatically; no manual DB browser work is needed.

1. Run the admin/db setup script once:

```bash
python create_admin.py
```

This will:
- Create all tables in `instance/hospital.db`.
- Create a default admin user

## Features

### Admin
- Pre‑created admin user (no admin self‑registration).
- Dashboard showing:
  - Total number of doctors.
  - Total number of patients.
  - Upcoming and past appointments.
- Manage doctors:
  - Create doctor accounts (with department, qualifications, experience, bio).
  - Edit doctor details.
  - Activate / blacklist / delete doctor accounts.
- Manage patients:
  - View all registered patients.
  - Edit patient details.
  - Activate / blacklist / delete patient accounts.
- View appointment and treatment details:
  - View a doctor’s weekly availability and free slots.
  - View a patient’s completed appointment history.

### Doctor
- Login to a doctor dashboard.
- View upcoming appointments (ordered by date and time).
- Set and update availability for specific dates:
  - Per‑day schedule with shift start and end hour.
  - One schedule row per doctor per date.
- Treat patients:
  - Open an appointment and record diagnosis, prescription, and notes.
  - Mark appointments as **Completed**.
- View patient history for patients they have treated.

### Patient
- Self‑registration and login.
- Patient dashboard:
  - List of all departments/specializations.
  - Upcoming booked appointments.
- Doctor discovery:
  - Browse all doctors.
  - View doctors by department.
  - View detailed doctor profile and free slots for the next 7 working days.
- Appointment management:
  - Book an appointment with a chosen doctor on weekdays (Mon–Fri) only.
  - Time‑slot selection constrained by doctor’s schedule.
  - Prevents double booking for:
    - The doctor (no two appointments at the same time).
    - The patient (no overlapping bookings).
  - Cancel existing appointments.
- View complete treatment history for completed appointments.

### Security and Validation
- Authentication and session management using Flask‑Login.
- Role‑based authorization (separate routes for admin/doctor/patient).
- Password hashing via Flask‑Bcrypt.
- CSRF‑protected forms and server‑side validation using Flask‑WTF / WTForms.
- Soft blocking via `is_active_user` flag (blacklisting).
