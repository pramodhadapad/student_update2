from flask import Blueprint, render_template, request, flash, redirect, url_for
from utils.db import mongo
from utils.decorators import token_required, role_required

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@token_required
@role_required('admin')
def dashboard():
    users_count = mongo.db.users.count_documents({})
    assignments_count = mongo.db.assignments.count_documents({})
    return render_template('admin/dashboard.html', users_count=users_count, assignments_count=assignments_count)
