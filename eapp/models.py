from sqlalchemy import Column, Integer
from sqlalchemy.orm import relationship
from eapp import db, app
import hashlib
from enum import Enum as RoleEnum
from flask_login import UserMixin
from sqlalchemy import Column, Integer, String, Enum


class BaseModel(db.Model):
    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)

class BaseModel(db.Model):
    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)

class UserRoleEnum(RoleEnum):
    ADMIN = 1
    USER = 2
    MANAGER = 3

class User(BaseModel, UserMixin):
    name = Column(String(50), nullable=False)
    username = Column(String(50), nullable=False, unique=True)
    password = Column(String(100), nullable=False)
    avatar = Column(String(100), default='https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg')
    user_role = Column(Enum(UserRoleEnum), default=UserRoleEnum.USER)


    def __str__(self):
        return self.name

if __name__ == '__main__':
    with app.app_context():
        db.create_all()


        pwd = hashlib.md5('123456'.encode('utf-8')).hexdigest()
        for name, username, role in [('Quản trị', 'admin', UserRoleEnum.ADMIN),
                                     ('Nhân viên A', 'nhanvien1', UserRoleEnum.USER)]:
            if not User.query.filter_by(username=username).first():
                db.session.add(User(name=name, username=username,
                                    password=pwd, user_role=role))
        db.session.commit()