from flask import Blueprint, render_template, request, flash, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from utils.db import mongo
import jwt
from config import Config
import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = mongo.db.users.find_one({'email': email})
        
        if user and check_password_hash(user['password'], password):
            token = jwt.encode({
                'user_id': str(user['_id']),
                'role': user['role'],
                'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
            }, Config.SECRET_KEY, algorithm='HS256')
            
            # Use cookies for simplicity or localStorage in frontend
            # For this dashboard implementation, I'll prefer cleaner URL redirection and minimal client-side JS for auth if possible,
            # but usually it's better to store token in cookie.
            
            # Redirect based on role
            if user['role'] == 'student':
                resp = redirect(url_for('student.dashboard'))
            elif user['role'] == 'teacher':
                resp = redirect(url_for('teacher.dashboard'))
            elif user['role'] == 'admin':
                resp = redirect(url_for('admin.dashboard'))
            else:
                flash('Invalid role', 'error')
                return redirect(url_for('auth.login'))
            
            resp.set_cookie('token', token)
            return resp
        
        flash('Invalid email or password', 'error')
    
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    # Only for demo purposes, usually only Admin creates users or specific flow
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role') # teacher or student
        name = request.form.get('name')
        
        if mongo.db.users.find_one({'email': email}):
            flash('Email already exists')
            return redirect(url_for('auth.register'))
        
        hashed_password = generate_password_hash(password)
        mongo.db.users.insert_one({
            'email': email,
            'password': hashed_password,
            'role': role,
            'name': name,
            'created_at': datetime.datetime.utcnow()
        })
        
        flash('Registration successful. Please login.')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')

@auth_bp.route('/logout')
def logout():
    resp = redirect(url_for('auth.login'))
    resp.set_cookie('token', '', expires=0)
    return resp
