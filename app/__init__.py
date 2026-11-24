from flask import Flask
from config import Config
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate


app = Flask(__name__)          #init flask instance
app.config.from_object(Config) #is used to load configuration settings into your Flask application.
db = SQLAlchemy(app)           #db.Model is a base class provided by Flask-SQLAlchemy that acts as a master blueprint for database tables
migrate = Migrate(app,db)      #initializes Flask-Migrate, for handling database migrations with Flask, allows you to track changes to your database schema and apply them in a controlled way, making it easier to update your database as your application evolves.

#gets all the routes and models and stuff when the app is runned so that we can see the stuff, it is effectively linked.
from app import routes, models
