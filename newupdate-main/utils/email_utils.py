import logging
from flask import current_app, render_template_string
from flask_mail import Message
from app import mail

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def send_email(subject, recipients, body, html=None):
    """
    Helper function to send email. 
    If mail config is invalid or fails, logs the email content instead.
    """
    try:
        msg = Message(subject, sender=current_app.config.get('MAIL_USERNAME'), recipients=recipients)
        msg.body = body
        if html:
            msg.html = html
        
        with current_app.app_context():
            mail.send(msg)
        logger.info(f"Email sent to {recipients}")
    except Exception as e:
        logger.error(f"Failed to send email to {recipients}: {e}")
        logger.info(f"--- MOCKED EMAIL START ---\nTo: {recipients}\nSubject: {subject}\nBody: {body}\n--- MOCKED EMAIL END ---")

def send_assignment_notification(assignment, student_emails):
    """
    Sends a notification to students about a new assignment.
    """
    if not student_emails:
        return

    subject = f"New Assignment: {assignment['title']}"
    body = f"""
    Hello Student,
    
    A new assignment has been posted:
    
    Title: {assignment['title']}
    Subject: {assignment['subject']}
    Deadline: {assignment['deadline']}
    
    Please log in to the portal to view details and submit.
    """
    
    # Send individually to avoid sharing all emails, or use BCC
    # For now, simplistic loop or bulk BCC
    # To avoid spamming logs, we'll send one BCC email if possible, or loop
    
    # Flask-Mail supports BCC. let's use that for efficiency
    try:
        msg = Message(subject, 
                      sender=current_app.config.get('MAIL_USERNAME'), 
                      recipients=[current_app.config.get('MAIL_USERNAME')], # Send to self
                      bcc=student_emails)
        msg.body = body
        
        with current_app.app_context():
            mail.send(msg)
        logger.info(f"Assignment notification sent to {len(student_emails)} students")
    except Exception as e:
        logger.error(f"Failed to send assignment notification: {e}")
        # Log content for verification
        logger.info(f"--- MOCKED ASSIGNMENT EMAIL ---\nBCC: {student_emails}\nSubject: {subject}\nBody: {body}\n--- END ---")

def send_deadline_warning(assignment, student_emails):
    """
    Sends a deadline warning to students.
    """
    if not student_emails:
        return

    subject = f"Reminder: Assignment Deadline Tomorrow - {assignment['title']}"
    body = f"""
    Hello Student,
    
    This is a reminder that the following assignment is due tomorrow:
    
    Title: {assignment['title']}
    Subject: {assignment['subject']}
    Deadline: {assignment['deadline']}
    
    Please ensure you submit your work on time.
    """
    
    try:
        msg = Message(subject, 
                      sender=current_app.config.get('MAIL_USERNAME'), 
                      recipients=[current_app.config.get('MAIL_USERNAME')],
                      bcc=student_emails)
        msg.body = body
        
        with current_app.app_context():
            mail.send(msg)
        logger.info(f"Deadline warning sent to {len(student_emails)} students")
    except Exception as e:
         logger.error(f"Failed to send deadline warning: {e}")
         logger.info(f"--- MOCKED DEADLINE EMAIL ---\nBCC: {student_emails}\nSubject: {subject}\nBody: {body}\n--- END ---")
