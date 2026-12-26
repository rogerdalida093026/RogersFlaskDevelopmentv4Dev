# v11a 2026-12-19 Added /items route
# v11b 2026-12-19 Used Posts data in Items route
# v11c 2026-12-20 Added New Item route
# v11d 2026-12-20 Added ItemForm
# v12a 2026-12-21 To publish to PythonAnywhere
# v12b 2026-12-23 To publish to Render. Installed gunicorn
# v12c 2026-12-23 Revised the requirements.txt
# v12d 2026-12-23 Renamed flaskblog.py to app.py
# v12e 2026-12-24 Converted the layout for Items to use the Table Layout
# v12f 2026-12-25 Changed the Items page number link from home to items
# v13a 2026-12-25 Added Tasks Forms
# v13b 2026-12-25 Changed the Tasks page number link from items to tasks
# v13c 2026-12-26 Added Messages Forms
# v13d 2026-12-26 Added create_message.html


import os
import secrets
#from itsdangerous import TimedJSONWebSignatureSerializer as Serializer
#from itsdangerous import URLSafeTimedSerializer as Serializer
from itsdangerous.url_safe import URLSafeSerializer as Serializer

from PIL import Image
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
#from flaskblog import app, db, bcrypt
from wtforms import StringField, PasswordField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from datetime import datetime
from flask import Flask, render_template, url_for, flash, redirect, request, abort
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from forms import RegistrationForm, LoginForm, PostForm, ResetPasswordForm, ItemForm, TaskForm, MessageForm 
from flask_login import LoginManager
#from flaskblog import login_manager
from flask_login import LoginManager
from flask_login import UserMixin
from flask_login import login_user, current_user, logout_user, login_required
from flask_mail import Mail
from flask_mail import Message

app = Flask(__name__)
app.config['SECRET_KEY'] = '5791628bb0b13ce0c676dfde280ba245'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

login_manager = LoginManager(app)
login_manager = LoginManager()
login_manager.init_app(app)
#login_manager.login_view = 'auth.login'  # Where to send users who need to log in
#v4d used Corey's setting in Lesson 6 the code below works
login_manager.login_view = 'login'  # Where to send users who need to log in
login_manager.login_message_category = 'info'

# from init __init__.py

# Outlook Email Configuration
app.config["MAIL_SERVER"] = "smtp.office365.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USE_SSL"] = False
app.config["MAIL_USERNAME"] = os.environ.get("MAIL_USERNAME")
app.config["MAIL_PASSWORD"] = os.environ.get("MAIL_PASSWORD")
app.config["MAIL_DEFAULT_SENDER"] = os.environ.get("MAIL_DEFAULT_SENDER")
# End Outlook Email Configuration

# GMail Email Configuration
app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USE_SSL"] = False
app.config["MAIL_USERNAME"] = os.environ.get("MAIL_USERNAME")
app.config["MAIL_PASSWORD"] = os.environ.get("MAIL_PASSWORD")
app.config["MAIL_DEFAULT_SENDER"] = os.environ.get("MAIL_DEFAULT_SENDER")
# End GMail Email Configuration


# From Video
app.config["MAIL_SERVER"] = "smtp.gmail.com"  # SMTP Server
app.config["MAIL_PORT"] = 587  # Port for TLS
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USE_SSL"] = False
app.config["MAIL_USERNAME"] = "xxxxr.xxxxxx.ph2@gmail.com"  # Your email
app.config["MAIL_USERNAME"] = os.environ.get("MAIL_USERNAME")  # Your email
app.config["MAIL_PASSWORD"] = "xxxx xxxx xxxx xxxx" # App Password Follow this 16 Digit Format, need to Turn-On the 2-Factor Authentication, and create a "Google App Password", then grab this number
app.config["MAIL_PASSWORD"] = os.environ.get("MAIL_PASSWORD")  # App password or actual password
app.config["MAIL_DEFAULT_SENDER"] = "xxxxx.xxxxxx.ph2@gmail.com"
app.config["MAIL_DEFAULT_SENDER"] = os.environ.get("MAIL_DEFAULT_SENDER")
# End From Video


posts2 = [
    {
        'author': 'Roger Dalida',
        'title': 'A-69874',
        'content': 'Lenovo Laptop',
        'date_posted': 'April 20, 2026'
    },
    {
        'author': 'Roger Dalida',
        'title': 'A-97575',
        'content': 'Lenovo Desktop PC',
        'date_posted': 'April 21, 2026'
    }

]


mail = Mail(app)

@login_manager.user_loader
def load_user(user_id):
  return User.query.get(int(user_id))  # Fetch user from your database  

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    image_file = db.Column(db.String(20), nullable=False, default='default.jpg')
    password = db.Column(db.String(60), nullable=False)
    posts = db.relationship('Post', backref='author', lazy=True)

    def get_reset_token(self, expires_sec=1800):
        #s = Serializer(app.config['SECRET_KEY'], expires_sec)
        s = Serializer(app.config['SECRET_KEY'], salt='12345')

        #return s.dumps({'user_id': self.id}).decode('utf-8')
        return s.dumps({'user_id': self.id})
    
    @staticmethod
    def verify_reset_token(token):
        s = Serializer(app.config['SECRET_KEY'])
        try:
            user_id = s.loads(token)['user_id']
        except:
            return None
        return User.query.get(user_id)
    
    def __repr__(self):
        return f"User('{self.username}', '{self.email}', '{self.image_file}')"


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def __repr__(self):
        return f"Post('{self.title}', '{self.date_posted}')"


class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    content = db.Column(db.Text, nullable=False)
    #user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def __repr__(self):
        return f"Item('{self.title}', '{self.date_posted}')"


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    content = db.Column(db.Text, nullable=False)
    duedate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    priority = db.Column(db.Integer, nullable=True, default=1)
    is_completed = db.Column(db.Boolean, nullable=True, default=False)
    category = db.Column(db.String(100), nullable=True)

    #user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def __repr__(self):
        return f"Item('{self.title}', '{self.date_posted}')"


#2026-12-26 Copied from Task db Model
class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    content = db.Column(db.Text, nullable=False)
    duedate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    priority = db.Column(db.Integer, nullable=True, default=1)
    is_completed = db.Column(db.Boolean, nullable=True, default=False)
    category = db.Column(db.String(100), nullable=True)

    #user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def __repr__(self):
        return f"Item('{self.title}', '{self.date_posted}')"
#2026-12-26 Copied from Task db Model



@app.route("/")
@app.route("/home")
def home():
    page = request.args.get('page', 1, type=int)
    posts = Post.query.order_by(Post.date_posted.desc()).paginate(page=page, per_page=5)
    return render_template('home.html', posts=posts)


# * * * *  I T E M S * * * *
# 2026-12-19 copied from home
@app.route("/items")
def items():
    page = request.args.get('page', 1, type=int)
    posts2 = Item.query.order_by(Item.date_posted.desc()).paginate(page=page, per_page=5)
    return render_template('items2.html', posts=posts2)
# * * * *  E N D    I T E M S * * * *
# 2026-12-19 copied from home


# * * * *  T A S K S  * * * *
# 2026-12-25 copied from items
@app.route("/tasks")
def tasks():
    page = request.args.get('page', 1, type=int)
    posts2 = Task.query.order_by(Task.date_posted.desc()).paginate(page=page, per_page=5)
    return render_template('tasks.html', posts=posts2)
# * * * *  E N D    I T E M S * * * *
# 2026-12-25 copied from items


# * * * *  M E S S A G E S   * * * *
# 2026-12-25 copied from items
@app.route("/messages")
def messages():
    page = request.args.get('page', 1, type=int)
    posts2 = Message.query.order_by(Message.date_posted.desc()).paginate(page=page, per_page=5)
    return render_template('messages.html', posts=posts2)
# * * * *  E N D    M E S S A G E S * * * *
# 2026-12-25 copied from items


@app.route("/about")
def about():
    return render_template('about.html', title='About')


@app.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(username=form.username.data, email=form.email.data, password=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash(f'Your account has been created! You are now able to log in', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register', form=form)


@app.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('home'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
    return render_template('login.html', title='Login', form=form)


@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('home'))


def save_picture(form_picture):
   random_hex = secrets.token_hex(8)
   _, f_ext = os.path.splitext(form_picture.filename)
   picture_fn = random_hex + f_ext
   picture_path = os.path.join(app.root_path, 'static/profile_pics', picture_fn)

   output_size = (125, 125)
   i = Image.open(form_picture)
   i.thumbnail(output_size)
   i.save(picture_path)

   return picture_fn

@app.route("/account", methods=['GET', 'POST'])
@login_required
def account():
   form = UpdateAccountForm()
   if form.validate_on_submit():
      if form.picture.data:
         picture_file = save_picture(form.picture.data) 
         current_user.image_file = picture_file
      current_user.username = form.username.data
      current_user.email = form.email.data
      db.session.commit()
      flash('Your account has been updated!', 'success')
      return redirect(url_for('account'))

   elif request.method == 'GET':
      form.username.data = current_user.username
      form.email.data = current_user.email
   image_file = url_for('static', filename='profile_pics/' + current_user.image_file)
   return render_template('account.html', title='Account', 
                          image_file=image_file, form=form)


if __name__ == '__main__':
    app.run(debug=True)



class UpdateAccountForm(FlaskForm):
    username = StringField('Username',
                           validators=[DataRequired(), Length(min=2, max=20)])
    email = StringField('Email',
                        validators=[DataRequired(), Email()])
    picture = FileField('Update Profile Picture', validators=[FileAllowed(['jpg', 'png'])])
    submit = SubmitField('Update')

    def validate_username(self, username):
        if username.data != current_user.username:
           user = User.query.filter_by(username=username.data).first()
           if user:
               raise ValidationError('That username is taken. Please choose a different one.')

    def validate_email(self, email):
        if email.data != current_user.email:
           user = User.query.filter_by(email=email.data).first()
           if user:
               raise ValidationError('That email is taken. Please choose a different one.')


@app.route("/post/new", methods=['GET', 'POST'])
@login_required
def new_post():
   form = PostForm()
   if form.validate_on_submit():
      post = Post(title=form.title.data, content=form.content.data, author=current_user)
      db.session.add(post)
      db.session.commit()
      flash('Your post has been created!', 'success') 
      return redirect(url_for('home'))

   return render_template('create_post.html', title='New Post', 
                          form=form, legend='New Post') 



@app.route("/item/new", methods=['GET', 'POST'])
@login_required
def new_item():
   form = ItemForm()   # form = PostForm()
   if form.validate_on_submit():
      #post = Post(title=form.title.data, content=form.content.data, author=current_user)
      item = Item(title=form.title.data, content=form.content.data) 
      db.session.add(item)
      db.session.commit()
      flash('Your item has been created!', 'success') 
      return redirect(url_for('items'))

   return render_template('create_item.html', title='New Item', 
                          form=form, legend='New Item') 



@app.route("/task/new", methods=['GET', 'POST'])
@login_required
def new_task():
   form = TaskForm()   # form = PostForm()
   if form.validate_on_submit():
      #post = Post(title=form.title.data, content=form.content.data, author=current_user)
      #item = Item(title=form.title.data, content=form.content.data) 
      item = Task(title=form.title.data, content=form.content.data) 

      db.session.add(item)
      db.session.commit()
      flash('Your task has been created!', 'success') 
      return redirect(url_for('tasks'))

   return render_template('create_task.html', title='New Task', 
                          form=form, legend='New Task') 


@app.route("/message/new", methods=['GET', 'POST'])
@login_required
def new_message():
   form = MessageForm()   # form = PostForm()
   if form.validate_on_submit():
      #post = Post(title=form.title.data, content=form.content.data, author=current_user)
      #item = Item(title=form.title.data, content=form.content.data) 
      item = Message(title=form.title.data, content=form.content.data) 

      db.session.add(item)
      db.session.commit()
      flash('Your message has been created!', 'success') 
      return redirect(url_for('messages'))

   return render_template('create_message.html', title='New Message', 
                          form=form, legend='New Message') 



@app.route("/post/<int:post_id>")
def post(post_id):
   post = Post.query.get_or_404(post_id)
   return render_template('post.html', title=post.title, post=post)


@app.route("/post/<int:post_id>/update", methods=['GET', 'POST'])
@login_required
def update_post(post_id):
   post = Post.query.get_or_404(post_id)
   if post.author != current_user:
       abort(403)
   form = PostForm()
   if form.validate_on_submit():    
       post.title = form.title.data
       post.content = form.content.data
       db.session.commit()
       flash('Your post has been updated!', 'success')
       return redirect(url_for('post', post_id=post.id))
   elif request.method == 'GET':
       form.title.data = post.title
       form.content.data = post.content

   return render_template('create_post.html', title='Update Post', 
                          form=form, legend='Update Post') 


@app.route("/post/<int:post_id>/delete", methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.author != current_user:
        abort(403)
    db.session.delete(post)
    db.session.commit()
    flash('Your post has been deleted!', 'success')
    return redirect(url_for('home'))


@app.route("/user/<string:username>")
def user_posts(username):
    page = request.args.get('page', 1, type=int)
    user = User.query.filter_by(username=username).first_or_404()
    posts = Post.query.filter_by(author=user)\
        .order_by(Post.date_posted.desc())\
        .paginate(page=page, per_page=5)
    return render_template('user_posts.html', posts=posts, user=user)


def send_reset_email(user):
    token = user.get_reset_token()

    #msg = Message('Password Reset Request',
    #              #sender='noreply@demo.com',
    #              sender=os.environ.get("MAIL_USERNAME"),
    #              recipients=[user.email])

    msg = Message(
        "Password Reset Request - v10b-1314", 
        recipients=[user.email]
    )
    
    msg.body = f'''To reset your password, visit the following link:
{url_for('reset_token', token=token, _external=True)}

If you did not make this request then simply ignore this email and no changes will be made.
'''
    #mail.send(msg)

    try:
        mail.send(msg)
        return "Email sent successfully!"
    except Exception as e:
        return str(e)

@app.route("/reset_password", methods=['GET', 'POST'])
def reset_request():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = RequestResetForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        send_reset_email(user)
        flash('An email has been sent with instructions to reset your password.', 'info')
        return redirect(url_for('login'))
    return render_template('reset_request.html', title='Reset Password', form=form)


@app.route("/reset_password/<token>", methods=['GET', 'POST'])
def reset_token(token):
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    user = User.verify_reset_token(token)
    if user is None:
        flash('That is an invalid or expired token', 'warning')
        return redirect(url_for('reset_request'))
    form = ResetPasswordForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user.password = hashed_password
        db.session.commit()
        flash('Your password has been updated! You are now able to log in', 'success')
        return redirect(url_for('login'))
    return render_template('reset_token.html', title='Reset Password', form=form)


class RequestResetForm(FlaskForm):
    email = StringField('Email',
                        validators=[DataRequired(), Email()])
    submit = SubmitField('Request Password Reset')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user is None:
            raise ValidationError('There is no account with that email. You must register first.')

