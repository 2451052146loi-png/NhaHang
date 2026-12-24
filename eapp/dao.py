from eapp.models import User
from eapp import app, db
import hashlib
from sqlalchemy import func
import cloudinary.uploader

def authenticate(username, password):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())
    return User.query.filter(User.username.__eq__(username.strip()),
                             User.password.__eq__(password)).first()

def get_user_by_id(user_id):
    return User.query.get(user_id)


def add_user(name, username, password, avatar):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())
    u = User(name=name.strip(), username=username.strip(), password=password)

    if avatar:
        res = cloudinary.uploader.upload(avatar)   # upload ảnh đại diện
        u.avatar = res['secure_url']

    db.session.add(u)
    db.session.commit()



