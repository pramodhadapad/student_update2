from flask import Blueprint, render_template, request, flash, redirect, url_for, g, current_app, send_from_directory
from utils.db import mongo
from utils.decorators import token_required, role_required
import datetime
from bson.objectid import ObjectId
import os
from werkzeug.utils import secure_filename
from utils.email_utils import send_assignment_notification

teacher_bp = Blueprint('teacher', __name__)

@teacher_bp.route('/dashboard')
@token_required
@role_required('teacher')
def dashboard():
    assignments = list(mongo.db.assignments.find({'created_by': g.user_id}))
    return render_template('teacher/dashboard.html', assignments=assignments)

@teacher_bp.route('/create_assignment', methods=['GET', 'POST'])
@token_required
@role_required('teacher')
def create_assignment():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        deadline = request.form.get('deadline')
        subject = request.form.get('subject')
        year = request.form.get('year')
        semester = request.form.get('semester')
        
        attachment_path = None
        if 'attachment' in request.files:
            file = request.files['attachment']
            if file and file.filename != '':
                filename = secure_filename(f"assign_{g.user_id}_{datetime.datetime.now().timestamp()}_{file.filename}")
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                attachment_path = filename

        mongo.db.assignments.insert_one({
            'title': title,
            'description': description,
            'subject': subject,
            'year': year,
            'semester': semester,
            'deadline': deadline,
            'created_by': g.user_id,
            'attachment_path': attachment_path,
            'created_at': datetime.datetime.utcnow()
        })
        
        # Notify Students
        try:
            # In a real app, filtering by Year/Semester would be better if User model supported it
            # For now, notify all students as per user request context implies broad notification or model limits
            students = list(mongo.db.users.find({'role': 'student'}))
            student_emails = [s['email'] for s in students if 'email' in s]
            
            # Create a dict for the email function since we just inserted and didn't refetch
            assignment_data = {
                'title': title,
                'subject': subject,
                'deadline': deadline, # string from form
            }
            send_assignment_notification(assignment_data, student_emails)
        except Exception as e:
            print(f"Error sending notifications: {e}")

        flash('Assignment created!')
        return redirect(url_for('teacher.dashboard'))
        
    return render_template('teacher/create_assignment.html')

@teacher_bp.route('/assignment/<assignment_id>')
@token_required
@role_required('teacher')
def view_submissions(assignment_id):
    assignment = mongo.db.assignments.find_one({'_id': ObjectId(assignment_id)})
    submissions = list(mongo.db.submissions.find({'assignment_id': assignment_id}))
    
    # Enrich with student info
    for sub in submissions:
        student = mongo.db.users.find_one({'_id': ObjectId(sub['student_id'])})
        sub['student_name'] = student['name'] if student else 'Unknown'
        sub['grade'] = mongo.db.grades.find_one({'submission_id': str(sub['_id'])})
        
    return render_template('teacher/view_submissions.html', assignment=assignment, submissions=submissions)

@teacher_bp.route('/grade/<submission_id>', methods=['POST'])
@token_required
@role_required('teacher')
def grade_submission(submission_id):
    score = request.form.get('score')
    comments = request.form.get('comments')
    
    mongo.db.grades.update_one(
        {'submission_id': submission_id},
        {'$set': {
            'score': score,
            'comments': comments,
            'graded_by': g.user_id,
            'graded_at': datetime.datetime.utcnow()
        }},
        upsert=True
    )
    
    mongo.db.submissions.update_one(
        {'_id': ObjectId(submission_id)},
        {'$set': {'status': 'graded'}}
    )
    
    flash('Grade submitted')
    return redirect(request.referrer)

@teacher_bp.route('/download/<filename>')
@token_required
def download_file(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)

@teacher_bp.route('/delete_assignment/<assignment_id>', methods=['POST'])
@token_required
@role_required('teacher')
def delete_assignment(assignment_id):
    # Verify ownership or just role
    assignment = mongo.db.assignments.find_one({'_id': ObjectId(assignment_id)})
    if not assignment:
        flash('Assignment not found', 'error')
        return redirect(url_for('teacher.dashboard'))
        
    if assignment['created_by'] != g.user_id:
        flash('You can only delete your own assignments', 'error')
        return redirect(url_for('teacher.dashboard'))

    mongo.db.assignments.delete_one({'_id': ObjectId(assignment_id)})
    # Clean up related submissions
    mongo.db.submissions.delete_many({'assignment_id': assignment_id})
    
    flash('Assignment deleted successfully')
    return redirect(url_for('teacher.dashboard'))
