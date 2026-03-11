# admin blueprint - admin dashboard, company/student mgmt, etc
# stub for now, phase 3 will have the real routes

from flask import Blueprint

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/')
def admin_home():
    # placeholder to verify blueprint registration
    return 'admin blueprint works'
