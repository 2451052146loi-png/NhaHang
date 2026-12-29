from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

app = Flask(__name__)
app.secret_key = '*^(HKHGHJVJKHJKH(*@*(Y@*@YSUSGUSIGSUI'
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://3PRQ7eFxhA7zxp5.root:l6VjcKLC8SDGYmYJ@gateway01.ap-northeast-1.prod.aws.tidbcloud.com:4000/nhahangdb?charset=utf8mb4"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True
app.config['PAGE_SIZE'] = 9

db = SQLAlchemy(app=app)
login = LoginManager(app=app)
login.login_view = 'login_view'

from eapp import index,admin