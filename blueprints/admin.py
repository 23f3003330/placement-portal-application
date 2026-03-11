# admin blueprint - dashboard, manage companies, students, drives
# all routes need admin session check at the top

from flask import Blueprint, render_template, request, redirect, flash, session
from models import db
from models.model import User, CompanyProfile, StudentProfile, PlacementDrive, Application

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/dashboard')
def dashboard():
    # only admin can see this, checking session memory
    if session.get('role') != 'Admin':
        flash('access denied', 'danger')
        return redirect('/auth/login')

    # grab counts for the stat cards
    total_companies = CompanyProfile.query.count()
    total_students = StudentProfile.query.count()
    total_drives = PlacementDrive.query.count()
    total_applications = Application.query.count()

    # pending stuff admin needs to act on
    pending_companies = CompanyProfile.query.filter_by(approval_status=False).all()
    pending_drives = PlacementDrive.query.filter_by(status='Pending').all()

    # handle search if theres a query from the url params
    query = request.args.get('query', '')
    student_results = []
    company_results = []
    if query:
        # ilike means case-insensitive search in sqlalchemy, like SQL LIKE but smarter
        student_results = StudentProfile.query.filter(
            StudentProfile.name.ilike(f'%{query}%')
        ).all()
        company_results = CompanyProfile.query.filter(
            CompanyProfile.company_name.ilike(f'%{query}%')
        ).all()

    return render_template('admin/dashboard.html',
        total_companies=total_companies,
        total_students=total_students,
        total_drives=total_drives,
        total_applications=total_applications,
        pending_companies=pending_companies,
        pending_drives=pending_drives,
        query=query,
        student_results=student_results,
        company_results=company_results
    )


@admin_bp.route('/approve_company/<int:company_id>', methods=['POST'])
def approve_company(company_id):
    # sets company approval flag to true
    if session.get('role') != 'Admin':
        flash('access denied', 'danger')
        return redirect('/auth/login')

    company = CompanyProfile.query.get_or_404(company_id)
    company.approval_status = True
    db.session.commit()
    flash('company approved', 'success')
    return redirect('/admin/dashboard')


@admin_bp.route('/reject_company/<int:company_id>', methods=['POST'])
def reject_company(company_id):
    # deletes company if admin rejects them
    if session.get('role') != 'Admin':
        flash('access denied', 'danger')
        return redirect('/auth/login')

    company = CompanyProfile.query.get_or_404(company_id)
    user_id = company.user_id

    # delete the company profile first then the user
    db.session.delete(company)
    user = User.query.get(user_id)
    if user:
        db.session.delete(user)
    db.session.commit()
    flash('company rejected and removed', 'danger')
    return redirect('/admin/dashboard')


@admin_bp.route('/toggle_blacklist_company/<int:company_id>', methods=['POST'])
def toggle_blacklist_company(company_id):
    # switches blacklist state on or off for a company
    if session.get('role') != 'Admin':
        flash('access denied', 'danger')
        return redirect('/auth/login')

    company = CompanyProfile.query.get_or_404(company_id)

    if not company.is_blacklisted:
        # blacklist them and close all their drives too
        company.is_blacklisted = True
        for drive in company.drives:
            if drive.status in ['Pending', 'Approved']:
                drive.status = 'Closed'
        db.session.commit()
        flash('company blacklisted, all their drives closed', 'warning')
    else:
        # remove from blacklist
        company.is_blacklisted = False
        db.session.commit()
        flash('company removed from blacklist', 'success')

    return redirect('/admin/companies')


@admin_bp.route('/companies')
def companies():
    # just shows the list of all companies
    if session.get('role') != 'Admin':
        flash('access denied', 'danger')
        return redirect('/auth/login')

    all_companies = CompanyProfile.query.all()
    return render_template('admin/companies.html', companies=all_companies)


@admin_bp.route('/students')
def students():
    # shows table of all registered students
    if session.get('role') != 'Admin':
        flash('access denied', 'danger')
        return redirect('/auth/login')

    all_students = StudentProfile.query.all()
    return render_template('admin/students.html', students=all_students)


@admin_bp.route('/toggle_blacklist_student/<int:student_id>', methods=['POST'])
def toggle_blacklist_student(student_id):
    # stops a student from applying to drives if true
    if session.get('role') != 'Admin':
        flash('access denied', 'danger')
        return redirect('/auth/login')

    student = StudentProfile.query.get_or_404(student_id)

    if not student.is_blacklisted:
        student.is_blacklisted = True
        flash('student blacklisted', 'warning')
    else:
        student.is_blacklisted = False
        flash('student removed from blacklist', 'success')

    db.session.commit()
    return redirect('/admin/students')


@admin_bp.route('/drives')
def drives():
    # shows all placement drives posted by companies
    if session.get('role') != 'Admin':
        flash('access denied', 'danger')
        return redirect('/auth/login')

    all_drives = PlacementDrive.query.all()
    return render_template('admin/drives.html', drives=all_drives)


@admin_bp.route('/approve_drive/<int:drive_id>', methods=['POST'])
def approve_drive(drive_id):
    # makes drive visible to students
    if session.get('role') != 'Admin':
        flash('access denied', 'danger')
        return redirect('/auth/login')

    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = 'Approved'
    db.session.commit()
    flash('drive approved', 'success')
    return redirect('/admin/drives')


@admin_bp.route('/reject_drive/<int:drive_id>', methods=['POST'])
def reject_drive(drive_id):
    # rejects the drive so it wont be seen
    if session.get('role') != 'Admin':
        flash('access denied', 'danger')
        return redirect('/auth/login')

    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = 'Rejected'
    db.session.commit()
    flash('drive rejected', 'danger')
    return redirect('/admin/drives')


@admin_bp.route('/applications')
def applications():
    # lists every single application across all drives
    if session.get('role') != 'Admin':
        flash('access denied', 'danger')
        return redirect('/auth/login')

    all_apps = Application.query.all()
    return render_template('admin/applications.html', applications=all_apps)
