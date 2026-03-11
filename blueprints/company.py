# company blueprint - posting drives, reviewing applicants
# every route checks if user is a company and if theyre approved

from flask import Blueprint, render_template, request, redirect, flash, session
from models import db
from models.model import CompanyProfile, PlacementDrive, Application
from datetime import datetime

company_bp = Blueprint('company', __name__)


def get_company():
    # grabs the company profile for whoever is logged in
    # returns None if something is off
    user_id = session.get('user_id')
    if not user_id:
        return None
    return CompanyProfile.query.filter_by(user_id=user_id).first()


def check_company_access():
    # checks role, approval, blacklist all in one go
    # returns (None, redirect) if theres a problem, or (company, None) if all good
    if session.get('role') != 'Company':
        flash('access denied', 'danger')
        return None, redirect('/auth/login')

    company = get_company()
    if not company:
        flash('company profile not found', 'danger')
        return None, redirect('/auth/login')

    if not company.approval_status:
        flash('account pending approval', 'warning')
        return None, redirect('/auth/login')

    if company.is_blacklisted:
        flash('your account is blacklisted', 'danger')
        return None, redirect('/auth/login')

    return company, None


@company_bp.route('/dashboard')
def dashboard():
    # homepage for the company, shows their stats
    company, error = check_company_access()
    if error:
        return error

    # get all drives this company posted
    drives = PlacementDrive.query.filter_by(company_id=company.id).all()

    # count total applicants across all drives
    drive_ids = [d.id for d in drives]
    total_applicants = 0
    if drive_ids:
        total_applicants = Application.query.filter(
            Application.drive_id.in_(drive_ids)
        ).count()

    return render_template('company/dashboard.html',
        company=company,
        drives=drives,
        total_applicants=total_applicants
    )


@company_bp.route('/create_drive', methods=['GET'])
def create_drive_form():
    # just shows the form to post a new job
    company, error = check_company_access()
    if error:
        return error

    return render_template('company/create_drive.html')


@company_bp.route('/create_drive', methods=['POST'])
def create_drive():
    # takes form data and saves the new drive to db
    company, error = check_company_access()
    if error:
        return error

    job_title = request.form.get('job_title')
    description = request.form.get('description')
    eligibility_criteria = request.form.get('eligibility_criteria')
    salary = request.form.get('salary')
    location = request.form.get('location')
    deadline_str = request.form.get('deadline')

    # parse the date from the form
    deadline = datetime.strptime(deadline_str, '%Y-%m-%d').date()

    new_drive = PlacementDrive(
        company_id=company.id,
        job_title=job_title,
        description=description,
        eligibility_criteria=eligibility_criteria,
        salary=salary,
        location=location,
        deadline=deadline,
        status='Pending'
    )
    db.session.add(new_drive)
    db.session.commit()

    flash('drive submitted for admin approval', 'info')
    return redirect('/company/dashboard')


@company_bp.route('/edit_drive/<int:drive_id>', methods=['GET'])
def edit_drive_form(drive_id):
    # shows the form pre-filled with existing drive info
    company, error = check_company_access()
    if error:
        return error

    drive = PlacementDrive.query.get_or_404(drive_id)

    # make sure this drive belongs to this company
    if drive.company_id != company.id:
        flash('thats not your drive', 'danger')
        return redirect('/company/dashboard')

    # cant edit closed or rejected drives
    if drive.status in ['Closed', 'Rejected']:
        flash('cannot edit a closed or rejected drive', 'warning')
        return redirect('/company/dashboard')

    return render_template('company/edit_drive.html', drive=drive)


@company_bp.route('/edit_drive/<int:drive_id>', methods=['POST'])
def edit_drive(drive_id):
    # updates the database with whatever the company changed
    company, error = check_company_access()
    if error:
        return error

    drive = PlacementDrive.query.get_or_404(drive_id)

    if drive.company_id != company.id:
        flash('thats not your drive', 'danger')
        return redirect('/company/dashboard')

    # update all fields from the form
    drive.job_title = request.form.get('job_title')
    drive.description = request.form.get('description')
    drive.eligibility_criteria = request.form.get('eligibility_criteria')
    drive.salary = request.form.get('salary')
    drive.location = request.form.get('location')
    deadline_str = request.form.get('deadline')
    drive.deadline = datetime.strptime(deadline_str, '%Y-%m-%d').date()

    db.session.commit()
    flash('drive updated', 'success')
    return redirect('/company/dashboard')


@company_bp.route('/close_drive/<int:drive_id>', methods=['POST'])
def close_drive(drive_id):
    # marks drive as closed so students cant apply anymore
    company, error = check_company_access()
    if error:
        return error

    drive = PlacementDrive.query.get_or_404(drive_id)

    if drive.company_id != company.id:
        flash('thats not your drive', 'danger')
        return redirect('/company/dashboard')

    drive.status = 'Closed'
    db.session.commit()
    flash('drive closed', 'info')
    return redirect('/company/dashboard')


@company_bp.route('/delete_drive/<int:drive_id>', methods=['POST'])
def delete_drive(drive_id):
    # completely removes the drive from database if its still pending
    company, error = check_company_access()
    if error:
        return error

    drive = PlacementDrive.query.get_or_404(drive_id)

    if drive.company_id != company.id:
        flash('thats not your drive', 'danger')
        return redirect('/company/dashboard')

    # only let them delete pending drives, not ones with applications
    if drive.status != 'Pending':
        flash('can only delete a pending drive', 'warning')
        return redirect('/company/dashboard')

    db.session.delete(drive)
    db.session.commit()
    flash('drive deleted', 'danger')
    return redirect('/company/dashboard')


@company_bp.route('/applicants/<int:drive_id>')
def applicants(drive_id):
    # lists everyone who applied to this specific job
    company, error = check_company_access()
    if error:
        return error

    drive = PlacementDrive.query.get_or_404(drive_id)

    if drive.company_id != company.id:
        flash('thats not your drive', 'danger')
        return redirect('/company/dashboard')

    # get all applications for this drive
    apps = Application.query.filter_by(drive_id=drive.id).all()

    return render_template('company/applicants.html', drive=drive, applications=apps)


@company_bp.route('/update_application/<int:app_id>', methods=['POST'])
def update_application(app_id):
    # company changing student status to selected, rejected, etc
    company, error = check_company_access()
    if error:
        return error

    app = Application.query.get_or_404(app_id)

    # make sure the application is for one of this companys drives
    if app.drive.company_id != company.id:
        flash('not your application to update', 'danger')
        return redirect('/company/dashboard')

    app.status = request.form.get('status')
    app.remark = request.form.get('remark')
    db.session.commit()

    flash('application updated', 'success')
    return redirect(f'/company/applicants/{app.drive_id}')
