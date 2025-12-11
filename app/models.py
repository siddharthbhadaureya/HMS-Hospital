from app import db, login_manager
from flask_login import UserMixin

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='patient')
    is_active_user = db.Column(db.Boolean, default=True)
    department_id = db.Column(db.Integer, db.ForeignKey('department.id'))

    qualification = db.Column(db.String(100), nullable=True)
    experience = db.Column(db.String(50), nullable=True)
    description = db.Column(db.Text, nullable=True)

    appointments_as_patient = db.relationship('Appointment', foreign_keys='Appointment.patient_id', backref='patient',
                                              lazy=True, cascade="all, delete-orphan")
    appointments_as_doctor = db.relationship('Appointment', foreign_keys='Appointment.doctor_id', backref='doctor',
                                             lazy=True, cascade="all, delete-orphan")
    schedule = db.relationship('DoctorSchedule', backref='doctor', lazy=True, cascade="all, delete-orphan")


class DoctorSchedule(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    available_date = db.Column(db.Date, nullable=False)
    shift_start = db.Column(db.Integer, nullable=False, default=9)
    shift_end = db.Column(db.Integer, nullable=False, default=17)

    __table_args__ = (db.UniqueConstraint('doctor_id', 'available_date', name='_doctor_date_uc'),)


class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    doctors = db.relationship('User', backref='department', lazy=True)

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.Time, nullable=False)
    status = db.Column(db.String(30), nullable=False, default='Booked')
    treatment = db.relationship('Treatment', backref='appointment', uselist=False, lazy=True)

class Treatment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'), unique=True, nullable=False)
    diagnosis = db.Column(db.Text, nullable=False)
    prescription = db.Column(db.Text, nullable=True)
    notes = db.Column(db.Text, nullable=True)