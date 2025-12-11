from app import app, db, bcrypt
from app.models import User, Department

# You only need to run this file ONCE
def create_admin_and_db():
    with app.app_context():
        # Create all database tables
        db.create_all()

        # Check if admin already exists
        admin_user = User.query.filter_by(email='admin@hospital.com').first()
        if not admin_user:
            print("Creating admin user...")
            # Hash the admin password
            hashed_password = bcrypt.generate_password_hash('admin123').decode('utf-8')

            # Create the admin user
            admin = User(
                email='admin@hospital.com',
                password_hash=hashed_password,
                name='Admin User',
                role='admin'
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin user created.")

        # You can also add some dummy departments
        if Department.query.count() == 0:
            print("Creating departments...")
            depts = [Department(name='Cardiology'), Department(name='Neurology'), Department(name='Pediatrics')]
            db.session.bulk_save_objects(depts)
            db.session.commit()
            print("Departments created.")

if __name__ == "__main__":
    create_admin_and_db()