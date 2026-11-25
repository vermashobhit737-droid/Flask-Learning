from datetime import datetime,timezone
from typing import Optional
import sqlalchemy as sa
import sqlalchemy.orm as so
from app import db

#how migrate sees user =>

#Every time a class inherits from db.Model,
#  SQLAlchemy quietly registers that table's schema
#  into an internal registry called db.metadata.
#When flask db migrate runs, it calls Alembic script migrations/env.py. 
# That script simply looks at: target_metadata = current_app.extensions['migrate'].db.metadata
#It doesn't scan files on disk—it simply asks db.metadata:
# "What models have been imported into Python memory so far?"
  
class User(db.Model): #User(username,email,password hash)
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

