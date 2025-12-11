from flask import render_template, url_for, flash, redirect, request
from app import app, db, bcrypt
from flask_login import login_user, current_user, logout_user, login_required
from app.models import User, Department, Appointment, Treatment, DoctorSchedule
from app.forms import (
    RegistrationForm, LoginForm, AddDoctorForm, BookingForm,
    TreatmentForm, DoctorAvailabilityForm, EditDoctorForm,
    EditPatientForm, PatientProfileForm, DoctorSelfEditForm
)
import datetime
from datetime import date, timedelta, time, datetime

@app.route("/")
@app.route("/home")
def home():
    return render_template('home.html')

@app.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(name=form.name.data, email=form.email.data, password_hash=hashed_password, role='patient')
        db.session.add(user)
        db.session.commit()
        flash('Your account has been created! You are now able to log in', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register', form=form)

@app.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and not user.is_active_user:
            flash('Your account has been disabled. Contact Admin.', 'danger')
            return redirect(url_for('login'))
        if user and bcrypt.check_password_hash(user.password_hash, form.password.data):
            login_user(user, remember=form.remember.data)

            if user.role == 'admin':
                next_page = url_for('admin_dashboard')
            elif user.role == 'doctor':
                next_page = url_for('doctor_dashboard')
            else:
                next_page = url_for('patient_dashboard')
            return redirect(next_page)
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
    return render_template('login.html', title='Login', form=form)

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route("/profile")
@login_required
def my_profile():
    if current_user.role == 'patient':
        return redirect(url_for('edit_patient_profile'))
    elif current_user.role == 'doctor':
        return render_template('doctor_profile.html', user=current_user)
    else:
        return redirect(url_for('admin_dashboard'))

@app.route("/admin/dashboard")
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('home'))

    doctor_count = User.query.filter_by(role='doctor').count()
    patient_count = User.query.filter_by(role='patient').count()

    upcoming_appointments = Appointment.query.filter_by(status='Booked') \
        .order_by(Appointment.date, Appointment.time).all()

    past_appointments = Appointment.query.filter(
        Appointment.status.in_(['Completed', 'Cancelled'])
    ).order_by(Appointment.date.desc()).all()

    return render_template('admin_dashboard.html',
                           doctor_count=doctor_count,
                           patient_count=patient_count,
                           upcoming_appointments=upcoming_appointments,
                           past_appointments=past_appointments)

@app.route("/admin/add_doctor", methods=['GET', 'POST'])
@login_required
def admin_add_doctor():
    form = AddDoctorForm()
    form.department.choices = [(d.id, d.name) for d in Department.query.all()]

    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        doctor = User(
            name=form.name.data,
            email=form.email.data,
            password_hash=hashed_password,
            role='doctor',
            department_id=form.department.data,
            qualification=form.qualification.data,
            experience=form.experience.data,
            description=form.description.data
        )
        db.session.add(doctor)
        db.session.commit()
        flash(f'Doctor account created for {form.name.data}!', 'success')
        return redirect(url_for('admin_dashboard'))

    return render_template('add_doctor.html', title='Add Doctor', form=form)

@app.route("/admin/doctors")
@login_required
def manage_doctors():
    if current_user.role != 'admin': return redirect(url_for('home'))
    doctors = User.query.filter_by(role='doctor').all()
    return render_template('manage_doctors.html', doctors=doctors)

@app.route("/admin/patients")
@login_required
def manage_patients():
    if current_user.role != 'admin': return redirect(url_for('home'))
    patients = User.query.filter_by(role='patient').all()
    return render_template('manage_patients.html', patients=patients)

@app.route("/admin/toggle_status/<int:user_id>")
@login_required
def toggle_user_status(user_id):
    if current_user.role != 'admin': return redirect(url_for('home'))

    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot blacklist an admin!', 'danger')
    else:
        user.is_active_user = not user.is_active_user
        db.session.commit()
        status = "Activated" if user.is_active_user else "Blacklisted"
        flash(f'User {user.name} has been {status}.', 'info')

    return redirect(request.referrer or url_for('admin_dashboard'))


@app.route("/admin/delete_user/<int:user_id>")
@login_required
def delete_user(user_id):
    if current_user.role != 'admin': return redirect(url_for('home'))

    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot delete an admin!', 'danger')
    else:
        db.session.delete(user)
        db.session.commit()
        flash('User deleted successfully.', 'success')

    return redirect(request.referrer or url_for('admin_dashboard'))

@app.route("/admin/edit_doctor/<int:user_id>", methods=['GET', 'POST'])
@login_required
def edit_doctor(user_id):
    if current_user.role != 'admin': return redirect(url_for('home'))

    doctor = User.query.get_or_404(user_id)
    form = EditDoctorForm()
    form.department.choices = [(d.id, d.name) for d in Department.query.all()]

    if form.validate_on_submit():
        doctor.name = form.name.data
        doctor.email = form.email.data
        doctor.department_id = form.department.data
        doctor.qualification = form.qualification.data
        doctor.experience = form.experience.data
        doctor.description = form.description.data

        doctor.shift_start = form.shift_start.data
        doctor.shift_end = form.shift_end.data
        db.session.commit()
        flash('Doctor profile updated successfully', 'success')
        return redirect(url_for('manage_doctors'))

    elif request.method == 'GET':
        form.name.data = doctor.name
        form.email.data = doctor.email
        form.department.data = doctor.department_id
        form.qualification.data = doctor.qualification
        form.experience.data = doctor.experience
        form.description.data = doctor.description

    return render_template('edit_doctor.html', form=form, doctor=doctor)


@app.route("/doctor/update_availability", methods=['POST'])
@login_required
def update_doctor_availability():
    if current_user.role != 'doctor':
        return redirect(url_for('home'))

    form = DoctorAvailabilityForm()

    if form.validate_on_submit():
        schedule_entry = DoctorSchedule.query.filter_by(
            doctor_id=current_user.id,
            available_date=form.available_date.data
        ).first()

        if schedule_entry:
            schedule_entry.shift_start = form.shift_start.data
            schedule_entry.shift_end = form.shift_end.data
            flash(f'Schedule for {form.available_date.data} updated successfully!', 'success')
        else:
            new_schedule = DoctorSchedule(
                doctor_id=current_user.id,
                available_date=form.available_date.data,
                shift_start=form.shift_start.data,
                shift_end=form.shift_end.data
            )
            db.session.add(new_schedule)
            flash(f'Schedule for {form.available_date.data} added!', 'success')
        db.session.commit()
    return redirect(url_for('doctor_dashboard'))

@app.route("/admin/doctor_profile/<int:doctor_id>/")
@login_required
def admin_doctor_profile(doctor_id):
    if current_user.role != 'admin': return redirect(url_for('home'))

    doctor = User.query.get_or_404(doctor_id)

    today = date.today()
    working_days = []
    day_count = 0
    while len(working_days) < 7:
        current_day = today + timedelta(days=day_count)
        if current_day.weekday() < 5:
            working_days.append(current_day)
        day_count += 1

    schedule_summary = {}
    for wd in working_days:
        schedule_summary[wd] = get_free_slots_for_day(doctor.id, wd)

    return render_template('admin_doctor_profile.html', doctor=doctor, schedule_summary=schedule_summary)


@app.route("/admin/patient_history/<int:patient_id>")
@login_required
def admin_view_history(patient_id):
    if current_user.role != 'admin': return redirect(url_for('home'))

    patient = User.query.get_or_404(patient_id)
    history = Appointment.query.filter_by(patient_id=patient_id, status='Completed') \
        .order_by(Appointment.date.desc()).all()

    return render_template('admin_patient_history.html', patient=patient, history=history)


@app.route("/patient/dashboard")
@login_required
def patient_dashboard():
    if current_user.role != 'patient':
        return redirect(url_for('home'))
    upcoming_appointments = Appointment.query.filter_by(
        patient_id=current_user.id,
        status='Booked'
    ).order_by(Appointment.date, Appointment.time).all()

    all_departments = Department.query.all()

    return render_template('patient_dashboard.html',
                           upcoming_appointments=upcoming_appointments,
                           departments=all_departments)

@app.route("/patient/find_doctor")
@login_required
def find_doctor():
    doctors = User.query.filter_by(role='doctor').all()
    return render_template('find_doctor.html', doctors=doctors)


@app.route("/patient/book/<int:doctor_id>", methods=['GET', 'POST'])
@login_required
def book_appointment(doctor_id):
    doctor = User.query.get_or_404(doctor_id)
    form = BookingForm()

    selected_date = None
    if request.method == 'POST' and form.date.data:
        selected_date = form.date.data
    elif request.method == 'GET' and request.args.get('date'):
        try:
            selected_date = datetime.datetime.strptime(request.args.get('date'), '%Y-%m-%d').date()
        except:
            pass

    schedule_entry = None
    if selected_date:
        schedule_entry = DoctorSchedule.query.filter_by(
            doctor_id=doctor_id,
            available_date=selected_date
        ).first()

    slots = []
    start_hour = schedule_entry.shift_start if schedule_entry else 9
    end_hour = schedule_entry.shift_end if schedule_entry else 17

    for hour in range(start_hour, end_hour):
        time_value = f"{hour:02d}:00"
        time_label = f"{hour:02d}:00 - {hour + 1:02d}:00"
        slots.append((time_value, time_label))

    form.time.choices = slots
    if form.validate_on_submit():
        selected_date = form.date.data
        if selected_date.weekday() in [5, 6]:
            flash('Appointments can only be scheduled on weekdays (Monday-Friday).', 'danger')
            return redirect(url_for('book_appointment', doctor_id=doctor_id))
        selected_time_obj = datetime.strptime(form.time.data, "%H:%M").time()
        doctor_busy = Appointment.query.filter_by(
            doctor_id=doctor_id, date=selected_date, time=selected_time_obj, status='Booked'
        ).first()

        patient_busy = Appointment.query.filter_by(
            patient_id=current_user.id, date=selected_date, time=selected_time_obj, status='Booked'
        ).first()

        if doctor_busy:
            flash('The doctor is busy at this time.', 'danger')
        elif patient_busy:
            flash('You already have an appointment at this time!', 'danger')
        else:
            new_appt = Appointment(
                patient_id=current_user.id, doctor_id=doctor_id,
                date=selected_date, time=selected_time_obj, status='Booked'
            )
            db.session.add(new_appt)
            db.session.commit()
            flash('Appointment booked!', 'success')
            return redirect(url_for('patient_dashboard'))
    return render_template('book_appointment.html', form=form, doctor=doctor)


@app.route("/patient/cancel/<int:appt_id>")
@login_required
def cancel_appointment(appt_id):
    appt = Appointment.query.get_or_404(appt_id)
    is_authorized = (appt.patient_id == current_user.id) or (appt.doctor_id == current_user.id)

    if not is_authorized:
        flash('You are not authorized to cancel this appointment.', 'danger')
        if current_user.role == 'doctor':
            return redirect(url_for('doctor_dashboard'))
        return redirect(url_for('patient_dashboard'))

    appt.status = 'Cancelled'
    db.session.commit()
    flash(f'Appointment cancelled.', 'success')

    if current_user.role == 'doctor':
        return redirect(url_for('doctor_dashboard'))
    else:
        return redirect(url_for('patient_dashboard'))

@app.route("/patient/department/<int:dept_id>")
@login_required
def view_doctors_by_department(dept_id):
    if current_user.role != 'patient': return redirect(url_for('home'))

    department = Department.query.get_or_404(dept_id)
    doctors = User.query.filter_by(role='doctor', department_id=dept_id, is_active_user=True).all()

    return render_template('view_doctors_by_department.html', department=department, doctors=doctors)


@app.route("/patient/doctor_profile/<int:doctor_id>")
@login_required
def patient_view_doctor_profile(doctor_id):
    if current_user.role != 'patient': return redirect(url_for('home'))
    doctor = User.query.get_or_404(doctor_id)
    today = date.today()
    working_days = []
    day_count = 0
    while len(working_days) < 7:
        current_day = today + timedelta(days=day_count)
        if current_day.weekday() < 5:
            working_days.append(current_day)
        day_count += 1
    schedule_summary = {}
    for wd in working_days:
        schedule_summary[wd] = get_free_slots_for_day(doctor.id, wd)

    return render_template('patient_doctor_profile.html', doctor=doctor, schedule_summary=schedule_summary)

def get_free_slots_for_day(doctor_id, target_date):
    schedule = DoctorSchedule.query.filter_by(
        doctor_id=doctor_id,
        available_date=target_date
    ).first()

    start_hr = schedule.shift_start if schedule else 9
    end_hr = schedule.shift_end if schedule else 17

    booked_appts = Appointment.query.filter_by(
        doctor_id=doctor_id,
        date=target_date,
        status='Booked'
    ).order_by(Appointment.time).all()

    free_slots = []
    current_free_start = time(start_hr, 0)
    for appt in booked_appts:
        booked_start = appt.time
        if booked_start > current_free_start:
            free_slots.append((current_free_start.strftime("%H%M"), booked_start.strftime("%H%M")))
        booked_end_time = (datetime.combine(target_date, booked_start) + timedelta(hours=1)).time()
        current_free_start = booked_end_time
    closing_time = time(end_hr, 0)

    if current_free_start < closing_time:
        free_slots.append((current_free_start.strftime("%H%M"), closing_time.strftime("%H%M")))
    formatted_free_slots = [f"{start[:2]}{start[2:]} - {end[:2]}{end[2:]}"
                            for start, end in free_slots if start != end]
    return formatted_free_slots

@app.route("/doctor/dashboard")
@login_required
def doctor_dashboard():
    if current_user.role != 'doctor':
        return redirect(url_for('home'))

    upcoming_appointments = Appointment.query.filter_by(
        doctor_id=current_user.id,
        status='Booked'
    ).order_by(Appointment.date, Appointment.time).all()

    today = date.today()
    working_days = []
    day_count = 0
    while len(working_days) < 7:
        current_day = today + timedelta(days=day_count)
        if current_day.weekday() < 5:
            working_days.append(current_day)
        day_count += 1

    schedule_summary = {}
    for wd in working_days:
        schedule_summary[wd] = get_free_slots_for_day(current_user.id, wd)

    availability_form = DoctorAvailabilityForm()

    return render_template('doctor_dashboard.html',
                           upcoming_appointments=upcoming_appointments,
                           availability_form=availability_form,
                           schedule_summary=schedule_summary)

@app.route("/doctor/treat/<int:appt_id>", methods=['GET', 'POST'])
@login_required
def treat_patient(appt_id):
    if current_user.role != 'doctor':
        return redirect(url_for('home'))
    appt = Appointment.query.get_or_404(appt_id)

    if appt.doctor_id != current_user.id:
        flash('You are not authorized to view this appointment.', 'danger')
        return redirect(url_for('doctor_dashboard'))

    form = TreatmentForm()
    if form.validate_on_submit():
        treatment = Treatment(
            appointment_id=appt.id,
            diagnosis=form.diagnosis.data,
            prescription=form.prescription.data,
            notes=form.notes.data
        )
        appt.status = 'Completed'
        db.session.add(treatment)
        db.session.commit()
        flash('Patient treatment record saved successfully.', 'success')
        return redirect(url_for('doctor_dashboard'))
    return render_template('treat_patient.html', form=form, appt=appt)


@app.route("/patient/history")
@login_required
def patient_history():
    if current_user.role != 'patient':
        return redirect(url_for('home'))
    history = Appointment.query.filter_by(
        patient_id=current_user.id,
        status='Completed'
    ).order_by(Appointment.date.desc()).all()

    return render_template('patient_history.html', history=history)


@app.route("/doctor/patient_history/<int:patient_id>")
@login_required
def doctor_view_history(patient_id):
    if current_user.role != 'doctor':
        return redirect(url_for('home'))
    patient = User.query.get_or_404(patient_id)
    history = Appointment.query.filter_by(patient_id=patient_id, status='Completed') \
        .order_by(Appointment.date.desc()).all()
    return render_template('admin_patient_history.html', patient=patient, history=history)

@app.route("/admin/edit_patient/<int:user_id>", methods=['GET', 'POST'])
@login_required
def edit_patient(user_id):
    if current_user.role != 'admin': return redirect(url_for('home'))
    patient = User.query.get_or_404(user_id)
    form = EditPatientForm(original_user_id=patient.id)

    if form.validate_on_submit():
        patient.name = form.name.data
        patient.email = form.email.data
        db.session.commit()
        flash('Patient profile updated successfully!', 'success')
        return redirect(url_for('manage_patients'))

    elif request.method == 'GET':
        form.name.data = patient.name
        form.email.data = patient.email

    return render_template('edit_patient.html', form=form, patient=patient)

@app.route("/admin/appointment_details/<int:appt_id>")
@login_required
def admin_view_appointment_details(appt_id):
    if current_user.role != 'admin':
        return redirect(url_for('home'))
    appointment = Appointment.query.get_or_404(appt_id)

    return render_template('admin_appointment_details.html', appointment=appointment)

@app.route("/patient/edit_profile", methods=['GET', 'POST'])
@login_required
def edit_patient_profile():
    if current_user.role != 'patient':
        flash('Access denied.', 'danger')
        return redirect(url_for('home'))
    form = PatientProfileForm(user_id=current_user.id)

    if form.validate_on_submit():
        current_user.name = form.name.data
        current_user.email = form.email.data
        db.session.commit()
        flash('Your profile has been updated successfully!', 'success')
        return redirect(url_for('patient_dashboard'))
    elif request.method == 'GET':
        form.name.data = current_user.name
        form.email.data = current_user.email

    return render_template('edit_patient_profile.html', form=form)


@app.route("/doctor/edit_profile", methods=['GET', 'POST'])
@login_required
def edit_doctor_profile():
    if current_user.role != 'doctor':
        flash('Access denied.', 'danger')
        return redirect(url_for('home'))

    form = DoctorSelfEditForm(user_id=current_user.id)
    form.department.choices = [(d.id, d.name) for d in Department.query.all()]

    if form.validate_on_submit():
        current_user.name = form.name.data
        current_user.email = form.email.data
        current_user.department_id = form.department.data
        current_user.qualification = form.qualification.data
        current_user.experience = form.experience.data
        current_user.description = form.description.data

        db.session.commit()
        flash('Your profile has been updated successfully!', 'success')
        return redirect(url_for('my_profile'))

    elif request.method == 'GET':
        form.name.data = current_user.name
        form.email.data = current_user.email
        form.department.data = current_user.department_id
        form.qualification.data = current_user.qualification
        form.experience.data = current_user.experience
        form.description.data = current_user.description

    return render_template('edit_doctor_profile.html', form=form)