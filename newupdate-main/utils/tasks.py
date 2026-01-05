from utils.db import mongo
from utils.email_utils import send_deadline_warning
from datetime import datetime, timedelta
from flask import current_app

def check_deadlines():
    """
    Checks for assignments due in approx 24 hours and sends warnings.
    Should be scheduled to run hourly.
    """
    with current_app.app_context():
        try:
            # Current time
            now = datetime.now()
            
            # Find assignments that haven't had a warning sent yet
            # And are not past due (optional optimization)
            assignments = mongo.db.assignments.find({
                'warning_sent': {'$ne': True},
                'deadline': {'$exists': True}
            })
            
            for assign in assignments:
                try:
                    deadline_str = assign['deadline']
                    # datetime-local format is usually YYYY-MM-DDTHH:MM
                    deadline = datetime.strptime(deadline_str, '%Y-%m-%dT%H:%M')
                    
                    time_diff = deadline - now
                    
                    # Check if deadline is between 23 and 25 hours from now (approx 1 day away)
                    # This assumes the job runs hourly.
                    if timedelta(hours=23) <= time_diff <= timedelta(hours=25):
                        
                        # Fetch students
                        students = list(mongo.db.users.find({'role': 'student'}))
                        student_emails = [s['email'] for s in students if 'email' in s]
                        
                        send_deadline_warning(assign, student_emails)
                        
                        # Mark as sent
                        mongo.db.assignments.update_one(
                            {'_id': assign['_id']},
                            {'$set': {'warning_sent': True}}
                        )
                        print(f"Sent deadline warning for assignment: {assign['title']}")
                        
                except ValueError:
                    # Handle date parse error if format is different
                    print(f"Date parse error for assignment {assign.get('_id')}: {assign.get('deadline')}")
                    continue
                    
        except Exception as e:
            print(f"Error in check_deadlines job: {e}")
