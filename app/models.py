from datetime import datetime,timezone
from typing import Optional
import sqlalchemy as sa
import sqlalchemy.orm as so
from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import login
from hashlib import md5

##Inheriting from UserMixin provides default implementations for all the 4 things automatically
# is_authenticated :- whether the user is already logged in or not
# is_active :- is this account allowed to log in? (True by default, we can use this ban people)
# is_anonymous :- is this an unauthenticated guest? (opposite of is_authenticated)
# get_id() :- what string should go in the session cookie? returns user's unique ID (from database) as a str
#             which is then used by Flask-login to store in session cookie 

##note about is_anonymous:
#1) if you have a real, banned/deactivated user (is_active = False), (is_authenticated actually returns self.is_active),
# is_authenticated is False, while is_anonymous is still False 
# (they're a known user who's inactive, not an anonymous visitor).
# 2) nice english
# other than that, you can just use !is_authenticated

##question about get_id() :- couldnt use just have stored an int?
#answer :- not every database uses int as ID's idiot.
# anyhting can be turned into a str, but anything cant be turned into an int

class User(UserMixin, db.Model): #User(username,email,password hash)
                      #^ (inheritance) User class inherits all the ORM by passing db.Model into your class definition
        #sqlalchemy.orm.Mapped[int]
    id : so.Mapped[int] = so.mapped_column(primary_key=True) 
#   ^name of col          ^creates the actual col, with primary key = True
#         ^wrapper-type hint

    username : so.Mapped[str] = so.mapped_column(sa.String(64), index=True, unique=True)

    email : so.Mapped[str] = so.mapped_column(sa.String(120), index=True, unique=True)

    password_hash : so.Mapped[Optional[str]] = so.mapped_column(sa.String(256))

    posts : so.WriteOnlyMapped['Post'] = so.relationship(
        back_populates='author'
    )

    about_me : so.Mapped[Optional[str]] = so.mapped_column(sa.String(140))

    last_seen : so.Mapped[Optional[datetime]] = so.mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )

    def set_password(self,password):
        self.password_hash = generate_password_hash(password)

    def check_password(self,password):
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash,password)

    # The new "avatar()" method of the User class returns the URL of the user's avatar image,
    # scaled to the requested size in pixels. For users that don't have an avatar registered,
    # an "identicon" image will be generated.

    def avatar(self,size):
        digest = md5(self.email.lower().encode('utf-8')).hexdigest()
        return f'https://www.gravatar.com/avatar/{digest}?id=identicon&s={size}'
    
    # To generate the MD5 hash, We first convert the email to lower case, as this is required 
    # by the Gravatar service. Then, because the MD5 support in Python 
    # works on bytes and not on strings, We encode the string as bytes before passing it on 
    # to the hash function.
    
    def __repr__(self): #controls how an object is represented as text when printed or inspected in the console.
        return f'<User {self.username} ({self.email})>'

class Post(db.Model): #Post(body,author)
    id : so.Mapped[int] = so.mapped_column(primary_key=True)

    body : so.Mapped[str] = so.mapped_column(sa.String(140))

    timestamp : so.Mapped[datetime] = so.mapped_column(
        index=True,default=lambda: datetime.now(timezone.utc)
    )

    user_id : so.Mapped[int] = so.mapped_column(sa.ForeignKey(User.id),index=True)

    author : so.Mapped[User] = so.relationship(back_populates='posts')

    def __repr__(self):
        return f'<Post {self.body}>'

@login.user_loader
def load_user(id):
    #SELECT user.id, user.username, user.email, user.password_hash (ie, *)
    #FROM user
    #WHERE user.id = (the id we gave)
    return db.session.get(User, int(id))

# Before even running that SELECT, 
# db.session.get() checks SQLAlchemy's in-memory identity map
# for the current request—if that User was already loaded during the same request,
# it skips the SQL query altogether and hands back the cached object.