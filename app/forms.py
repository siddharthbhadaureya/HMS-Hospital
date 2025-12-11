from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    PasswordField,
    SubmitField,
    BooleanField,
    SelectField,
    TextAreaField,
)
from wtforms.fields import DateField, TimeField
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    ValidationError,
)
from app.models import User

class RegistrationForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Sign Up')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('That email is already taken.')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')


class AddDoctorForm(FlaskForm):
    name = StringField('Doctor Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    department = SelectField('Department', coerce=int, validators=[DataRequired()])
    qualification = StringField('Qualifications')
    experience = StringField('Experience')
    description = TextAreaField('Short Bio')
    submit = SubmitField('Create Doctor Account')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('That email is already registered.')

class EditDoctorForm(FlaskForm):
    name = StringField('Doctor Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    department = SelectField('Department', coerce=int, validators=[DataRequired()])
    qualification = StringField('Qualifications')
    experience = StringField('Experience')
    description = TextAreaField('Short Bio')
    shift_start = SelectField('Shift Start (24h)', coerce=int, choices=[(i, f'{i}:00') for i in range(0, 24)])
    shift_end = SelectField('Shift End (24h)', coerce=int, choices=[(i, f'{i}:00') for i in range(0, 24)])

    submit = SubmitField('Update Profile')


class DoctorAvailabilityForm(FlaskForm):
    available_date = DateField('Select Date', validators=[DataRequired()])
    choices = [(i, f'{i:02d}:00') for i in range(9, 18)]
    shift_start = SelectField('Shift Start', coerce=int, choices=choices, validators=[DataRequired()])
    shift_end = SelectField('Shift End', coerce=int, choices=choices, validators=[DataRequired()])
    submit = SubmitField('Update Schedule')

class BookingForm(FlaskForm):
    date = DateField('Date', validators=[DataRequired()])
    time = SelectField('Available Time Slots', coerce=str, validators=[DataRequired()])
    submit = SubmitField('Book Appointment')

class TreatmentForm(FlaskForm):
    diagnosis = TextAreaField('Diagnosis', validators=[DataRequired()])
    prescription = TextAreaField('Prescription', validators=[DataRequired()])
    notes = TextAreaField('Doctor Notes')
    submit = SubmitField('Submit Treatment & Complete Visit')


class EditPatientForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Update Profile')
    def __init__(self, original_user_id, *args, **kwargs):
        super(EditPatientForm, self).__init__(*args, **kwargs)
        self.original_user_id = original_user_id
    def validate_email(self, field):
        user = User.query.filter_by(email=field.data).first()
        if user and user.id != self.original_user_id:
            raise ValidationError('That email is already registered by another account.')

class PatientProfileForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Update Profile')
    def __init__(self, user_id, *args, **kwargs):
        super(PatientProfileForm, self).__init__(*args, **kwargs)
        self.user_id = user_id
    def validate_email(self, field):
        user = User.query.filter_by(email=field.data).first()
        if user and user.id != self.user_id:
            raise ValidationError('That email is already registered by another account.')


class DoctorSelfEditForm(FlaskForm):
    name = StringField('Doctor Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    department = SelectField('Department', coerce=int, validators=[DataRequired()])
    qualification = StringField('Qualifications')
    experience = StringField('Experience')
    description = TextAreaField('Short Bio')
    submit = SubmitField('Update My Profile')

    def __init__(self, user_id, *args, **kwargs):
        super(DoctorSelfEditForm, self).__init__(*args, **kwargs)
        self.user_id = user_id

    def validate_email(self, field):
        from app.models import User
        user = User.query.filter_by(email=field.data).first()
        if user and user.id != self.user_id:
            raise ValidationError('That email is already registered by another account.')