from flask import Flask

from app import app
import sqlalchemy.orm as so
import sqlalchemy as sa
from app import app,db
from app.models import User,Post

@app.shell_context_processor
def make_shell_context():
    return {"sa" : sa, "so" : so, "db" : db, "User" : User, "Post" : Post}


if __name__ == "__main__":
    app.run(debug=True)

#rm C:\Developer\.vscode\settings.json
