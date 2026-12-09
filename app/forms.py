from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, ValidationError, Email, EqualTo, Length
import sqlalchemy as sa
from app import db
from app.models import User

class LoginForm(FlaskForm):
    username = StringField('username', validators=[DataRequired()]) #username is object of stringfield
    password = PasswordField('password', validators=[DataRequired()])
    remember_me = BooleanField('Remember me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username',validators=[DataRequired()])
    email = StringField('Email',validators=[DataRequired(),Email()])
    #                                                      ^will ensure that what the user types in this field matches the structure of an email address.
    password = PasswordField('Password',validators=[DataRequired()])
    password2 = PasswordField(
        'Repeat Password',validators=[DataRequired(),EqualTo('password')]
        #                                             ^will make sure that its value is identical to the one for the first password field.
    )
    submit = SubmitField('Register')

    # When you add any methods that match the pattern validate_<field_name>, 
    # WTForms takes those as custom validators and invokes them in addition 
    # to the stock validators

    # These queries will never find more than one result, 
    # so instead of running them with "db.session.scalars()"
    # we're using "db.session.scalar()"
    def validate_username(self,username):
        user = db.session.scalar(sa.select(User).where(
            User.username == username.data
        ))
        if user is not None:
            raise ValidationError('Please use a different username.')

    def validate_email(self,email):
        user = db.session.scalar(sa.select(User).where(
            User.email == email.data
        ))
        if user is not None:
            raise ValidationError('Please use a different email')

class EditProfileForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    about_me = TextAreaField('About me',validators=[Length(min=0,max=140)])
    #          ^TextAreaField, which is a multi-line box in which the user can enter text
    #                                               ^Length, which will make sure that the text entered is between 0 and 140 characters
    #                                                the space we have allocated for the corresponding field in the database.
    submit = SubmitField('Submit')