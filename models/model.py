# all the database models for the placement portal
# using flask-sqlalchemy, pretty straightforward stuff

from models import db
from sqlalchemy import UniqueConstraint


class User(db.Model):
    # base user table, stores login creds and role
    # role can be 'Admin', 'Company', or 'Student'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)


class CompanyProfile(db.Model):
    # company details, linked to a user account
    # approval_status is false until admin approves them
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    company_name = db.Column(db.String(150), nullable=False)
    hr_contact = db.Column(db.String(100), nullable=False)
    website = db.Column(db.String(200), nullable=True)
    approval_status = db.Column(db.Boolean, default=False)
    is_blacklisted = db.Column(db.Boolean, default=False)

    # relationship back to user, makes it easy to grab user info
    user = db.relationship('User', backref='company_profile')


class StudentProfile(db.Model):
    # student profile, also linked to user
    # resume_path stores the file path if they upload one
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    resume_path = db.Column(db.String(200), nullable=True)
    is_blacklisted = db.Column(db.Boolean, default=False)

    # backref to user
    user = db.relationship('User', backref='student_profile')


class PlacementDrive(db.Model):
    # each drive is posted by a company
    # status goes: Pending - > Approved/Rejected, can also be Closed
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company_profile.id'), nullable=False)
    job_title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    eligibility_criteria = db.Column(db.String(300), nullable=True)
    salary = db.Column(db.String(50), nullable=True)
    location = db.Column(db.String(100), nullable=True)
    deadline = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='Pending')

    # link back to the company that posted it
    company = db.relationship('CompanyProfile', backref='drives')


class Application(db.Model):
    # tracks when a student applies to a drive
    # unique constraint so same student cant apply twice to same drive
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.id'), nullable=False)
    application_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='Applied')
    remark = db.Column(db.String(300), nullable=True)

    # prevent duplicate applications at the db level
    __table_args__ = (
        UniqueConstraint('student_id', 'drive_id', name='unique_student_drive'),
    )

    # relationships to easily access student and drive info
    student = db.relationship('StudentProfile', backref='applications')
    drive = db.relationship('PlacementDrive', backref='applications')
