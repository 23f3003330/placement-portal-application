# auth blueprint  handles login, register, logout
# all the auth routes go here

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from models import db
from models.model import User, CompanyProfile, StudentProfile

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET'])
def login_page():
    # just show the login form to the user
    return render_template('auth/login.html')


@auth_bp.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')

    # check if user even exists in our database
    user = User.query.filter_by(username=username).first()
    if not user:
        flash('username not found', 'danger')
        # redirect sends user to a different url without them doing anything
        return redirect(url_for('auth.login_page'))

    # werkzeug handles password hashing so we never store plain text passwords
    if not check_password_hash(user.password_hash, password):
        flash('wrong password', 'danger')
        return redirect(url_for('auth.login_page'))

    # if company, check if they got approved yet
    if user.role == 'Company':
        company = CompanyProfile.query.filter_by(user_id=user.id).first()
        if company and not company.approval_status:
            flash('account pending admin approval', 'warning')
            return redirect(url_for('auth.login_page'))
        if company and company.is_blacklisted:
            flash('account has been blacklisted', 'danger')
            return redirect(url_for('auth.login_page'))

    # all good, save stuff in session
    # flask session stores user info between requests, like a temporary memory
    session['user_id'] = user.id
    session['role'] = user.role
    session['username'] = user.username

    flash('logged in successfully', 'success')

    # send them to the right dashboard based on role
    if user.role == 'Admin':
        return redirect('/admin/dashboard')
    elif user.role == 'Company':
        return redirect('/company/dashboard')
    elif user.role == 'Student':
        return redirect('/student/dashboard')

    return redirect(url_for('auth.login_page'))


@auth_bp.route('/register', methods=['GET'])
def register_page():
    # show the register form page
    return render_template('auth/register.html')


@auth_bp.route('/register', methods=['POST'])
def register():
    role = request.form.get('role')
    username = request.form.get('username')
    password = request.form.get('password')

    # check if username already taken
    # we check both python side and db has a unique constraint — double safety
    existing = User.query.filter_by(username=username).first()
    if existing:
        flash('username already taken', 'danger')
        return redirect(url_for('auth.register_page'))

    # hash the password before saving for security
    hashed_pw = generate_password_hash(password)

    # create the user record
    new_user = User(username=username, password_hash=hashed_pw, role=role)
    db.session.add(new_user)
    db.session.commit()

    # now create the profile based on role
    # this is a foreign key relationship, user_id links to the user table
    if role == 'Student':
        name = request.form.get('name')
        department = request.form.get('department')
        student = StudentProfile(
            user_id=new_user.id,
            name=name,
            department=department
        )
        db.session.add(student)
        db.session.commit()
        flash('account created! please login', 'success')

    elif role == 'Company':
        company_name = request.form.get('company_name')
        hr_contact = request.form.get('hr_contact')
        website = request.form.get('website')
        company = CompanyProfile(
            user_id=new_user.id,
            company_name=company_name,
            hr_contact=hr_contact,
            website=website,
            approval_status=False
        )
        db.session.add(company)
        db.session.commit()
        flash('registration done! waiting for admin to approve your account', 'info')

    return redirect(url_for('auth.login_page'))


@auth_bp.route('/logout')
def logout():
    # clear evrything and send them back
    # clears the flask session cookie completely
    session.clear()
    flash('logged out', 'info')
    return redirect(url_for('auth.login_page'))
