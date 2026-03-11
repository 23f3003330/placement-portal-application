# main app file for the placement portal
# sets up flask, db, blueprints, and seeds the admin user

from flask import Flask, redirect, render_template
from werkzeug.security import generate_password_hash
from models import db
from models.model import User
from blueprints import auth_bp, admin_bp, company_bp, student_bp

app = Flask(__name__)

# config stuff - sqlite db goes into instance folder automatically
app.config['SECRET_KEY'] = 'dev-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placement.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# hook up sqlalchemy with flask app
db.init_app(app)

with app.app_context():
    # creates all the tables if they dont exist yet
    db.create_all()

    # seed admin user on first run so we dont have to do it manually
    if not User.query.filter_by(username='admin').first():
        admin_user = User(
            username='admin',
            password_hash=generate_password_hash('admin123'),
            role='Admin'
        )
        db.session.add(admin_user)
        db.session.commit()
        print('admin user created successfully')
    else:
        print('admin user already exists, skipping seed')

# register all the blueprints with their url prefixes
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(company_bp, url_prefix='/company')
app.register_blueprint(student_bp, url_prefix='/student')


# send people to login if they hit the root url
@app.route('/')
def home():
    return redirect('/auth/login')


# catch bad urls and show a nicer page
@app.errorhandler(404)
def page_not_found(_):
    return render_template('404.html'), 404


if __name__ == '__main__':
    app.run(debug=True)
