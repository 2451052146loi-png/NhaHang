from flask import render_template, request, redirect, session, flash
from eapp import app, login, dao
from flask_login import login_user, logout_user, login_required
from eapp.models import UserRoleEnum

login.login_view = 'login_view'


@app.route('/')
@login_required
def home():
    return render_template('index.html')

@app.route('/login')       # GET: hiển thị form
def login_view():
    return render_template('login.html')

@app.route('/login', methods=['post'])    # POST: xử lý đăng nhập
def login_process():
    username = request.form.get('username')
    password = request.form.get('password')
    u = dao.authenticate(username=username, password=password)
    if u:
        login_user(user=u)
        flash(f'Đăng nhập thành công! Xin chào {u.name}', 'success')



    if u.user_role == UserRoleEnum.ADMIN:
        return redirect('/admin')
    return redirect('/')

@app.route('/register')
def register_view():
    return render_template('register.html')

@app.route('/register', methods=['post'])
def register_process():
    password = request.form.get('password')
    confirm = request.form.get('confirm')

    err_msg = None
    if not password or not confirm or password != confirm:
        err_msg = 'Mật khẩu KHÔNG khớp!'
    else:
        data = request.form.copy()
        del data['confirm']

        avatar = request.files.get('avatar')

        try:
            dao.add_user(**data, avatar=avatar)
            return redirect('/login')
        except Exception as ex:
            err_msg = str(ex)

    return render_template('register.html', err_msg=err_msg)


@app.route('/logout')
def logout_view():
    logout_user()
    return redirect('/login')

@login.user_loader                        # Flask-Login nạp user từ session
def load_user(user_id):
    return dao.get_user_by_id(user_id)


@app.route('/tables', defaults={'title': 'Bàn ăn'})
@app.route('/orders', defaults={'title': 'Gọi món'})
@app.route('/kitchen', defaults={'title': 'Bếp'})
@app.route('/cart', defaults={'title': 'Thanh toán'})
@login_required
def staff_page(title):
    return render_template('staff_page.html', title=title)

if __name__ == '__main__':
    with app.app_context():
        from eapp import admin
        app.run(debug=True)