from sqlalchemy import Column, Integer
from eapp import db, app


class BaseModel(db.Model):
    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)



if __name__ == '__main__':
    with app.app_context():
        db.create_all()
