from flask import Blueprint, render_template, request, redirect
from flask_login import login_user, logout_user
from models import db, User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            return redirect('/')
        else:
            return 'Login inválido'

    return render_template('login.html')


@auth_bp.route('/criar-admin')
def criar_admin():
    from models import db, User

    if User.query.filter_by(username='admin').first():
        return 'Admin já existe'

    user = User(username='admin')
    user.set_password('admin123')

    db.session.add(user)
    db.session.commit()

    return 'Admin criado com sucesso'



@auth_bp.route('/logout')
def logout():
    logout_user()
    return redirect('/login')
