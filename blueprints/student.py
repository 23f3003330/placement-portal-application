# student blueprint - profile, drive discovery, applications
# 

from flask import Blueprint

student_bp = Blueprint('student', __name__)


@student_bp.route('/')
def student_home():
    # quick test route
    return 'student blueprint works'
