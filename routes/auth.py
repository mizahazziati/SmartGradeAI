from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash, generate_password_hash
from models import db, User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('auth._role_redirect'))

    selected_role = request.args.get('role', '')

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['user_name'] = user.name
            session['user_username'] = user.username
            session['user_role'] = user.role
            flash(f'Welcome, {user.name}!', 'success')
            return redirect(url_for('auth._role_redirect'))

        flash('Invalid username or password.', 'danger')

    return render_template('login.html', selected_role=selected_role)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('auth._role_redirect'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        errors = []
        if not name:
            errors.append('Full name is required.')
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters.')
        if not email or '@' not in email:
            errors.append('A valid email address is required.')
        if len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if password != confirm_password:
            errors.append('Passwords do not match.')

        if not errors:
            if User.query.filter_by(username=username).first():
                errors.append('That username is already taken.')
            if User.query.filter_by(email=email).first():
                errors.append('An account with that email already exists.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('register.html', name=name, username=username, email=email)

        user = User(
            name=name,
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role='student'
        )
        db.session.add(user)
        db.session.commit()
        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/_redirect')
def _role_redirect():
    if session.get('user_role') == 'lecturer':
        return redirect(url_for('lecturer.dashboard'))
    return redirect(url_for('student.dashboard'))
