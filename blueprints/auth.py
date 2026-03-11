# auth blueprint - handles login, register, logout
# just a stub for now, will add actual routes in phase 2

from flask import Blueprint

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/')
def auth_home():
    # just to check if the blueprint is working
    return 'auth blueprint works'
