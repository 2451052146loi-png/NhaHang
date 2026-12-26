import math
from flask import render_template, request, redirect, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from eapp import app, dao, login, utils


def has_role(*roles):
    return current_user.is_authenticated and current_user.vai_tro and current_user.vai_tro.ma_vai_tro in roles


@app.route('/')
def index():
    kw = request.args.get('kw')
    nhom_mon_id = request.args.get('nhom_mon_id')
    page = int(request.args.get('page', 1))

    mon_ans = dao.load_mon_an(kw=kw, nhom_mon_id=nhom_mon_id, page=page)
    ban_trang_thai = request.args.get('ban_trang_thai', '')
    bans = dao.load_ban()
    if ban_trang_thai:
        bans = [b for b in bans if b.trang_thai == ban_trang_thai]
    ban_id = request.args.get('ban_id')
    if not ban_id and bans:
        ban_id = bans[0].id
    ban_chon = dao.get_ban_by_id(ban_id) if ban_id else None
    tab = request.args.get('tab', 'thuc_don')

    if ban_id and current_user.is_authenticated:
        phieu = dao.get_or_create_phieu(ban_id, current_user.id)
    else:
        phieu = dao.get_phieu_dang_mo_by_ban(ban_id) if ban_id else None
    tong_tien = sum(c.thanh_tien for c in phieu.chi_tiets) if phieu else 0
    thong_baos = dao.load_thong_bao_chua_doc(current_user.id) if current_user.is_authenticated else []

    page_size = app.config['PAGE_SIZE']
    total = dao.count_mon_an(kw=kw, nhom_mon_id=nhom_mon_id)
    return render_template('index.html',
                           mon_ans=mon_ans,
                           bans=bans,
                           ban_id=ban_id,
                           ban_chon=ban_chon,
                           tab=tab,
                           kw=kw,
                           nhom_mon_id=nhom_mon_id,
                           page=page,
                           phieu=phieu,
                           tong_tien=tong_tien,
                           thong_baos=thong_baos,
                           ban_trang_thai=ban_trang_thai,
                           pages=math.ceil(total / page_size))


@app.route('/api/goi-mon', methods=['post'])
def api_goi_mon():
    if not current_user.is_authenticated:
        return jsonify({'status': 401, 'err_msg': 'Vui lòng đăng nhập để gọi món!'})
    if not has_role('PHUC_VU', 'QUAN_TRI', 'QUAN_LY'):
        return jsonify({'status': 403, 'err_msg': 'Bạn không có quyền gọi món!'})
    try:
        data = request.json
        dao.them_mon_vao_phieu(
            ban_id=data.get('ban_id'),
            mon_an_id=data.get('mon_an_id'),
            so_luong=int(data.get('so_luong', 1)),
            ghi_chu=data.get('ghi_chu', ''),
            nhan_vien_id=current_user.id
        )
        return jsonify({'status': 200})
    except Exception as ex:
        return jsonify({'status': 400, 'err_msg': str(ex)})


@app.route('/api/gui-bep', methods=['post'])
def api_gui_bep():
    if not current_user.is_authenticated:
        return jsonify({'status': 401, 'err_msg': 'Vui lòng đăng nhập!'})
    if not has_role('PHUC_VU', 'QUAN_TRI', 'QUAN_LY'):
        return jsonify({'status': 403, 'err_msg': 'Bạn không có quyền gửi bếp!'})
    try:
        dao.xac_nhan_gui_bep(request.json.get('ban_id'))
        return jsonify({'status': 200})
    except Exception as ex:
        return jsonify({'status': 400, 'err_msg': str(ex)})


@app.route('/api/thong-bao/<int:tb_id>/da-doc', methods=['put'])
def api_da_doc_thong_bao(tb_id):
    if not current_user.is_authenticated:
        return jsonify({'status': 401, 'err_msg': 'Vui lòng đăng nhập!'})
    if not has_role('PHUC_VU', 'QUAN_TRI', 'QUAN_LY'):
        return jsonify({'status': 403, 'err_msg': 'Bạn không có quyền thao tác thông báo!'})
    dao.danh_dau_da_doc_thong_bao(tb_id)
    return jsonify({'status': 200})


@app.route('/bep')
@login_required
def bep_view():
    trang_thai = request.args.get('trang_thai', '')
    ds_mon = dao.load_mon_can_che_bien()
    if trang_thai:
        ds_mon = [c for c in ds_mon if c.trang_thai_che_bien == trang_thai]
    return render_template('bep.html', ds_mon=ds_mon, trang_thai=trang_thai)


@app.route('/api/bep/<int:chi_tiet_id>', methods=['put'])
def api_bep_cap_nhat(chi_tiet_id):
    if not current_user.is_authenticated:
        return jsonify({'status': 401, 'err_msg': 'Vui lòng đăng nhập!'})
    if not has_role('DAU_BEP', 'QUAN_TRI', 'QUAN_LY'):
        return jsonify({'status': 403, 'err_msg': 'Bạn không có quyền cập nhật trạng thái bếp!'})
    try:
        trang_thai = request.json.get('trang_thai')
        dao.cap_nhat_trang_thai_mon(chi_tiet_id, trang_thai)
        return jsonify({'status': 200})
    except Exception as ex:
        return jsonify({'status': 400, 'err_msg': str(ex)})


@app.route('/thanh-toan')
@login_required
def thanh_toan_view():
    ds_phieu = dao.load_phieu_chua_thanh_toan()
    phieu_id = request.args.get('phieu_id')
    hoa_don_id = request.args.get('hoa_don_id')

    phieu_chon = dao.get_phieu_by_id(phieu_id) if phieu_id else None
    chi_tiet_tien = utils.tinh_hoa_don(phieu_chon.chi_tiets, dao.get_quy_dinh()) if phieu_chon else None
    hoa_don_da_luu = dao.get_hoa_don_by_id(hoa_don_id) if hoa_don_id else None

    return render_template('thanh_toan.html',
                           ds_phieu=ds_phieu,
                           phieu_chon=phieu_chon,
                           chi_tiet_tien=chi_tiet_tien,
                           hoa_don_da_luu=hoa_don_da_luu)


@app.route('/api/thanh-toan/<int:phieu_id>', methods=['post'])
def api_thanh_toan(phieu_id):
    if not current_user.is_authenticated:
        return jsonify({'status': 401, 'err_msg': 'Vui lòng đăng nhập!'})
    if not has_role('THU_NGAN','QUAN_TRI', 'QUAN_LY'):
        return jsonify({'status': 403, 'err_msg': 'Bạn không có quyền thanh toán hóa đơn!'})
    try:
        hd = dao.thanh_toan_phieu(phieu_id, current_user.id)
        return jsonify({'status': 200, 'hoa_don_id': hd.id})
    except Exception as ex:
        return jsonify({'status': 400, 'err_msg': str(ex)})


@app.route('/register')
def register_view():
    return render_template('register.html')


@app.route('/register', methods=['post'])
def register_process():
    ho_ten = request.form.get('ho_ten', '').strip()
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')
    confirm = request.form.get('confirm', '')

    err_msg = None
    if not ho_ten or not username or not password.strip():
        err_msg = 'Vui lòng nhập đầy đủ thông tin!'
    elif password != confirm:
        err_msg = 'Mật khẩu xác nhận không khớp!'
    elif dao.get_user_by_username(username):
        err_msg = 'Tên đăng nhập đã tồn tại!'
    else:
        try:
            dao.add_user(ho_ten=ho_ten, username=username, password=password)
            flash('Đăng ký thành công! Tài khoản đang chờ Admin kích hoạt mới đăng nhập được.', 'success')
            return redirect('/login')
        except Exception as ex:
            err_msg = f'Lỗi hệ thống: {ex}'

    return render_template('register.html', err_msg=err_msg)


@app.route('/login')
def login_view():
    return render_template('login.html')


@app.route('/login', methods=['post'])
def login_process():
    username = request.form.get('username')
    password = request.form.get('password')

    u = dao.authenticate(username=username, password=password)
    next_url = request.args.get('next')
    if u:
        login_user(user=u)
        return redirect(next_url if next_url else '/')
    else:
        flash('Thông tin đăng nhập không hợp lệ! Vui lòng kiểm tra lại!', 'danger')
        return redirect('/login')


@app.route('/logout')
def logout_process():
    logout_user()
    return redirect('/login')


@app.context_processor
def common_responses():
    return {'nhom_mons': dao.load_nhom_mon()}


@login.user_loader
def get_user(user_id):
    return dao.get_user_by_id(user_id)


if __name__ == '__main__':
    with app.app_context():
        from eapp import admin
        app.run(debug=True)