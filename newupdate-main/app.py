from flask import Flask, render_template, redirect, url_for, g, request
from config import Config
from utils.db import init_db
import jwt
from flask_mail import Mail
from flask_apscheduler import APScheduler

# Initialize extensions
mail = Mail()
scheduler = APScheduler()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    # Initialize extensions
    init_db(app)
    mail.init_app(app)
    
    from utils.tasks import check_deadlines
    scheduler.init_app(app)
    scheduler.start()
    
    # Schedule the job to run every hour
    scheduler.add_job(id='check_deadlines', func=check_deadlines, trigger='interval', hours=1)

    # Register Blueprints
    from routes.auth import auth_bp
    from routes.student import student_bp
    from routes.teacher import teacher_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(student_bp, url_prefix='/student')
    app.register_blueprint(teacher_bp, url_prefix='/teacher')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    # Main route
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.before_request
    def load_user():
        g.user_id = None
        g.role = None
        
        token = request.cookies.get('token')
        if token:
            try:
                data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
                g.user_id = data['user_id']
                g.role = data['role']
            except:
                pass # Token invalid or expired

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
