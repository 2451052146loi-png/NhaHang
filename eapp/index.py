import math
from flask import render_template, request, redirect
from eapp import app, dao, login
from flask_login import login_user, logout_user


@app.route('/')
def index():
    mon_ans = dao.load_mon_an(kw=request.args.get('kw'),
                              nhom_mon_id=request.args.get('nhom_mon_id'),
                              page=int(request.args.get('page', 1)))
    bans = dao.load_ban()
    ban_id = request.args.get('ban_id')
    tab = request.args.get('tab', 'thuc_don')

    page_size = app.config['PAGE_SIZE']
    return render_template('index.html',
                           mon_ans=mon_ans,
                           bans=bans,
                           ban_id=ban_id,
                           tab=tab,
                           pages=math.ceil(dao.count_mon_an() / page_size))


@app.route('/bep')
def bep_view():
    ds_mon = dao.load_mon_can_che_bien()
    return render_template('bep.html', ds_mon=ds_mon)


@app.route('/thanh-toan')
def thanh_toan_view():
    ds_phieu = dao.load_phieu_chua_thanh_toan()
    return render_template('thanh_toan.html', ds_phieu=ds_phieu)


@app.route('/login')
def login_view():
    return render_template('login.html')


@app.route('/login', methods=['post'])
def login_process():
    username = request.form.get('username')
    password = request.form.get('password')

    u = dao.authenticate(username=username, password=password)
    if u:
        login_user(user=u)

    next = request.args.get('next')
    if next:
        return redirect(next)

    return redirect('/admin')


@app.route('/logout')
def logout_process():
    logout_user()
    return redirect('/login')


@app.context_processor
def common_responses():
    return {
        'nhom_mons': dao.load_nhom_mon()
    }


@login.user_loader
def get_user(user_id):
    return dao.get_user_by_id(user_id)


if __name__ == '__main__':
    with app.app_context():
        from eapp import admin
        app.run(debug=True)