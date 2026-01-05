from flask import Blueprint, render_template, request, flash, redirect, url_for, g, current_app
from utils.db import mongo
from utils.decorators import token_required, role_required
import os
from werkzeug.utils import secure_filename
import datetime
from bson.objectid import ObjectId

student_bp = Blueprint('student', __name__)

@student_bp.route('/dashboard')
@token_required
@role_required('student')
def dashboard():
    # Fetch all assignments
    assignments = list(mongo.db.assignments.find())
    
    # Enrich assignments with submission status
    for assign in assignments:
        submission = mongo.db.submissions.find_one({
            'assignment_id': str(assign['_id']),
            'student_id': g.user_id
        })
        if submission:
            assign['submission_status'] = 'Submitted'
            assign['grade'] = mongo.db.grades.find_one({'submission_id': str(submission['_id'])})
        else:
            assign['submission_status'] = 'Pending'
            
    return render_template('student/dashboard.html', assignments=assignments)

@student_bp.route('/submit/<assignment_id>', methods=['GET', 'POST'])
@token_required
@role_required('student')
def submit_assignment(assignment_id):
    assignment = mongo.db.assignments.find_one({'_id': ObjectId(assignment_id)})
    
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        
        file = request.files['file']
        uucms_number = request.form.get('uucms_number')

        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
            
        if file and file.filename.endswith('.pdf'):
            filename = secure_filename(f"{g.user_id}_{assignment_id}_{file.filename}")
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Check for existing submission to replace
            existing_sub = mongo.db.submissions.find_one({
                'assignment_id': assignment_id,
                'student_id': g.user_id
            })
            
            if existing_sub:
                mongo.db.submissions.update_one(
                    {'_id': existing_sub['_id']},
                    {'$set': {
                        'file_path': filename, 
                        'submitted_at': datetime.datetime.utcnow(),
                        'uucms_number': uucms_number
                    }}
                )
            else:
                mongo.db.submissions.insert_one({
                    'assignment_id': assignment_id,
                    'student_id': g.user_id,
                    'file_path': filename,
                    'submitted_at': datetime.datetime.utcnow(),
                    'uucms_number': uucms_number,
                    'status': 'pending'
                })
                
            flash('Assignment submitted successfully')
            return redirect(url_for('student.dashboard'))
        else:
            flash('Only PDF files are allowed')
            
    return render_template('student/submit.html', assignment=assignment)
