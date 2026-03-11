# models package init
# exports db and all models so other files can just do: from models import db, User, etc

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from models.model import User, CompanyProfile, StudentProfile, PlacementDrive, Application
