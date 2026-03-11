# student blueprint - profile, browse drives, apply, history
# every route checks if the user is a student first

from flask import Blueprint, render_template, request, redirect, flash, session, url_for
from werkzeug.utils import secure_filename
from models import db
from models.model import StudentProfile, PlacementDrive, Application, CompanyProfile
from datetime import date
import os

student_bp = Blueprint('student', __name__)

# only allow pdf uploads
ALLOWED_EXTENSIONS = {'pdf'}
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'uploads')


def get_student():
    # grab the student profile using the session user id
    user_id = session.get('user_id')
    if not user_id:
        return None
    return StudentProfile.query.filter_by(user_id=user_id).first()


def check_student_access():
    # checks if user is logged in as a student
    if session.get('role') != 'Student':
        flash('access denied', 'danger')
        return None, redirect('/auth/login')

    student = get_student()
    if not student:
        flash('student profile not found', 'danger')
        return None, redirect('/auth/login')

    return student, None


def allowed_file(filename):
    # check if the file is a pdf
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@student_bp.route('/dashboard')
def dashboard():
    # main page for student showing their quick stats
    student, error = check_student_access()
    if error:
        return error

    # count how many apps they have
    total_apps = Application.query.filter_by(student_id=student.id).count()

    # get last 3 applications to show recent activity
    recent_apps = Application.query.filter_by(student_id=student.id)\
        .order_by(Application.application_date.desc())\
        .limit(3).all()

    return render_template('student/dashboard.html',
        student=student,
        total_apps=total_apps,
        recent_apps=recent_apps
    )


@student_bp.route('/profile', methods=['GET'])
def profile():
    # just shows the student their own details
    student, error = check_student_access()
    if error:
        return error

    return render_template('student/profile.html', student=student)


@student_bp.route('/profile', methods=['POST'])
def upload_resume():
    # handles the file upload when they submit a pdf
    student, error = check_student_access()
    if error:
        return error

    if 'resume' not in request.files:
        flash('no file selected', 'warning')
        return redirect('/student/profile')

    file = request.files['resume']

    if file.filename == '':
        flash('no file selected', 'warning')
        return redirect('/student/profile')

    # make sure its a pdf
    if not allowed_file(file.filename):
        flash('only pdf files allowed', 'danger')
        return redirect('/student/profile')

    # save it with a safe filename
    filename = secure_filename(file.filename)
    # add user id to filename to avoid conflicts
    filename = f"resume_{student.user_id}_{filename}"

    # make sure the upload folder exsits
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    file.save(os.path.join(UPLOAD_FOLDER, filename))

    # store just the relative path in db
    student.resume_path = f"uploads/{filename}"
    db.session.commit()

    flash('resume uploaded', 'success')
    return redirect('/student/profile')


@student_bp.route('/drives')
def drives():
    # shows the big list of all available jobs
    student, error = check_student_access()
    if error:
        return error

    # get search params
    q = request.args.get('q', '')
    company_filter = request.args.get('company', '')

    # base query - only approved drives from non-blacklisted companies
    query = PlacementDrive.query.join(CompanyProfile).filter(
        PlacementDrive.status == 'Approved',
        CompanyProfile.is_blacklisted == False
    )

    # apply search filters if any
    if q:
        query = query.filter(
            db.or_(
                PlacementDrive.job_title.ilike(f'%{q}%'),
                PlacementDrive.description.ilike(f'%{q}%')
            )
        )

    if company_filter:
        query = query.filter(
            CompanyProfile.company_name.ilike(f'%{company_filter}%')
        )

    all_drives = query.all()

    return render_template('student/drives.html',
        drives=all_drives,
        student=student
    )


@student_bp.route('/drive/<int:drive_id>')
def drive_detail(drive_id):
    # shows the full details of one specific job post
    student, error = check_student_access()
    if error:
        return error

    drive = PlacementDrive.query.get_or_404(drive_id)

    # make sure its an approved drive from a non blacklisted company
    if drive.status != 'Approved' or drive.company.is_blacklisted:
        flash('this drive is not available', 'warning')
        return redirect('/student/drives')

    # check if they already applied
    existing_app = Application.query.filter_by(
        student_id=student.id,
        drive_id=drive.id
    ).first()

    already_applied = existing_app is not None

    return render_template('student/drive_detail.html',
        drive=drive,
        student=student,
        already_applied=already_applied,
        application=existing_app
    )


@student_bp.route('/apply/<int:drive_id>', methods=['POST'])
def apply(drive_id):
    # when they click apply, this creates the application row in db
    student, error = check_student_access()
    if error:
        return error

    # blacklisted students cant apply
    if student.is_blacklisted:
        flash('you are blacklisted and cannot apply', 'danger')
        return redirect(f'/student/drive/{drive_id}')

    # check if they already applied to this one
    existing = Application.query.filter_by(
        student_id=student.id,
        drive_id=drive_id
    ).first()

    if existing:
        flash('you already applied to this drive', 'warning')
        return redirect(f'/student/drive/{drive_id}')

    # all good, create the application
    new_app = Application(
        student_id=student.id,
        drive_id=drive_id,
        application_date=date.today(),
        status='Applied'
    )
    db.session.add(new_app)
    db.session.commit()

    flash('application submitted successfully', 'success')
    return redirect(f'/student/drive/{drive_id}')


@student_bp.route('/history')
def history():
    # lists every job the student has applied for so far
    student, error = check_student_access()
    if error:
        return error

    # get all their applications with drive and company info
    apps = Application.query.filter_by(student_id=student.id)\
        .order_by(Application.application_date.desc()).all()

    return render_template('student/history.html',
        applications=apps,
        student=student
    )
