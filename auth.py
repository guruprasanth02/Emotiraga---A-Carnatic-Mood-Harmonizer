# auth.py
from flask import Blueprint, render_template, redirect, url_for, flash, session, current_app
from forms import LoginForm, RegistrationForm
from werkzeug.security import generate_password_hash, check_password_hash
from bson.objectid import ObjectId

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        mongo = current_app.mongo
        user = mongo.db.users.find_one({'username': form.username.data})
        if user and check_password_hash(user['password'], form.password.data):
            session['user_id'] = str(user['_id'])
            flash('You have been logged in!', 'success')
            # THIS IS THE CORRECTED REDIRECT
            return redirect(url_for('main.home'))
        else:
            flash('Login Unsuccessful. Please check username and password', 'danger')
    return render_template('login.html', title='Login', form=form)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        mongo = current_app.mongo
        existing_user = mongo.db.users.find_one({'username': form.username.data})
        if existing_user:
            flash('That username is already taken. Please choose a different one.', 'warning')
            return render_template('register.html', title='Register', form=form)

        hashed_password = generate_password_hash(form.password.data)
        mongo.db.users.insert_one({
            'username': form.username.data,
            'password': hashed_password
        })
        flash('Your account has been created! You are now able to log in', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html', title='Register', form=form)

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.home'))