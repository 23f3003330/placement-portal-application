# company blueprint - drive posting, applicant review, etc
# just a stub route for now

from flask import Blueprint

company_bp = Blueprint('company', __name__)


@company_bp.route('/')
def company_home():
    # checking if this blueprint loads properly
    return 'company blueprint works'
