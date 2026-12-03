from flask import render_template
from eapp import app, login


@app.route('/')
def index():
    return render_template('index.html')




@login.user_loader
def get_user(user_id):
    return None


if __name__ == '__main__':
    with app.app_context():
        from eapp import admin
        app.run(debug=True)