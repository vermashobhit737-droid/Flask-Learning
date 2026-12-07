from flask import render_template, flash, redirect, url_for, request
from app import app
from app.forms import LoginForm, RegistrationForm
from flask_login import current_user, login_user, logout_user, login_required
import sqlalchemy as sa
from app import db
from app.models import User
from urllib.parse import urlsplit

@app.route('/')
@app.route('/index')
@login_required
def index():
    posts = [
        {
            'author': {'username': 'John'},
            'body': 'Beautiful day in Portland!'
        },
        {
            'author': {'username': 'Susan'},
            'body': 'The Avengers movie was so cool!'
        }
    ]
    return render_template('index.html', title='Home', posts=posts)

@app.route("/login", methods = ['GET','POST'])
def login():

    # if the user is already logged in, go back to index
    # cuz flask-login found a valid user ID in the session cookie
    # and loaded a real User object, whose UserMixin's is_authenticated was True
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    
    if form.validate_on_submit(): # shorthand for "self.is_submitted()" and "self.validate()"

        user = db.session.scalar(
            sa.select(User).where(User.username == form.username.data)
            # SELECT user.id, user.username, user.email, user.password_hash 
            # FROM user WHERE USERNAME = (the one we gave);

            # user holds a reference (memory address) to a 
            # User object in memory containing that specific user's columns
        )

        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password')
            return redirect(url_for('login'))

        # Since the password matched, you hand that database user
        # login_user calls user.get_id() which gives, say, 1
        # flask-login saves {"_user_id" : "1"} into flask session dictionary 
        # (The browser has it—Flask stores ZERO session cookies. Every user holds their own cookie in their own browser.)
        # if remember_me = True, it creates a long lived "remember_token" so you stay looged in even after closing the browser 

        # afterwards, flask says go back to /index, 
        # and attaches a signed cookie (a wristband in a way) to the response
        # Set-Cookie: (say) session=eyJfdXNlcl9pZCI6IjEifQ.signed_with_SECRET_KEY
        # user variable is destroyed from memory 

        # browser goes to /index (or later anywhere) and automatically flashes its wristband
        # flask checks the wristband using the SECRET_KEY (to see if someone tampered it or not)
        # so flask reads {"_user_id" : "1"}, flask-login realized that it only has "1" 
        # not the actual user, so it calls load_user(id) from models.py
        # Sqlalchemy fetches row 1 from app.db, flask stores the fresh User object in current_user
        # now, everyone can use current_user.username, or current_user.is_authenticated and stuff
        # flask sends the html page and current_user is discarded only for the cycle to repeat next time

        login_user(user,remember=form.remember_me.data)
        next_page = request.args.get('next')
        if not next_page or urlsplit(next_page).netloc != '':
            next_page = url_for('index')
        return redirect(next_page)
    
        # 1) If the login URL does not have a next argument, then the user is redirected to the index page.
        # 2) If the login URL includes a next argument that is set to a relative path 
        # (or in other words, a URL without the domain portion), then the user is redirected to that URL.
        # 3) If the login URL includes a next argument that is set to a full URL that includes a domain name, 
        # then this URL is ignored, and the user is redirected to the index page.
        # third case is in place to make the application more secure.
        # An attacker could insert a URL to a malicious site in the next argument, 
        # so the application only redirects when the URL is relative, which ensures that the redirect
        # stays within the same site as the application.

    return render_template("login.html",title = 'Sign In',form = form)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/register', methods=['GET','POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Congrats, you are registered to this shitty website')
        return redirect(url_for('login'))
    return render_template('register.html',title='Register',form=form)