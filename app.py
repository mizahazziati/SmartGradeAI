#app.py
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

# Ensure working directory is always the project root so relative paths
# inside the backend (models/flan_t5, chroma_db) resolve correctly.
os.chdir(BASE_DIR)

from dotenv import load_dotenv
load_dotenv(os.path.join(BASE_DIR, '.env'))

from flask import Flask, redirect, url_for, render_template, session
from models import db


def create_app():
    app = Flask(__name__)

    mysql_user = os.getenv('MYSQL_USER', 'root')
    mysql_password = os.getenv('MYSQL_PASSWORD', '')
    mysql_host = os.getenv('MYSQL_HOST', 'localhost')
    mysql_port = os.getenv('MYSQL_PORT', '3306')
    mysql_db = os.getenv('MYSQL_DB', 'smartgradeai')

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'smartgrade-ai-secret-key-2024')
    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"mysql+pymysql://{mysql_user}:{mysql_password}"
        f"@{mysql_host}:{mysql_port}/{mysql_db}?charset=utf8mb4"
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    from routes.auth import auth_bp
    from routes.lecturer import lecturer_bp
    from routes.student import student_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(lecturer_bp, url_prefix='/lecturer')
    app.register_blueprint(student_bp, url_prefix='/student')

    @app.route('/')
    def index():
        if 'user_id' in session:
            return redirect(url_for('auth._role_redirect'))
        return render_template('landing.html')

    with app.app_context():
        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    # use_reloader=False prevents Werkzeug from restarting the server when
    # heavy ML modules (torch, transformers) are imported mid-request, which
    # would drop the in-flight connection and cause "Failed to fetch".
    app.run(debug=True, port=5000, use_reloader=False, threaded=True)
