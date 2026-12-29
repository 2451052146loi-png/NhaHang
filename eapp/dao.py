import hashlib
from sqlalchemy import func
from eapp import app, db, utils
from eapp.models import (
    NhomMon, MonAn, VaiTro, NhanVien, Ban, PhieuGoiMon,
    ChiTietPhieuGoiMon, HoaDon, QuyDinh, ThongBao
)


def load_nhom_mon():
    return NhomMon.query.order_by('id').all()


def load_mon_an(kw=None, nhom_mon_id=None, page=1):
    query = MonAn.query.filter(MonAn.trang_thai == 'CON_BAN')

    if kw:
        query = query.filter(MonAn.ten_mon.contains(kw))
    if nhom_mon_id:
        query = query.filter(MonAn.nhom_mon_id == int(nhom_mon_id))

    page_size = app.config['PAGE_SIZE']
    start = (page - 1) * page_size
    return query.order_by('id').slice(start, start + page_size).all()


def count_mon_an(kw=None, nhom_mon_id=None):
    query = MonAn.query.filter(MonAn.trang_thai == 'CON_BAN')
    if kw:
        query = query.filter(MonAn.ten_mon.contains(kw))
    if nhom_mon_id:
        query = query.filter(MonAn.nhom_mon_id == int(nhom_mon_id))
    return query.count()


def load_ban():
    return Ban.query.order_by('id').all()


def get_ban_by_id(ban_id):
    return Ban.query.get(int(ban_id))


def get_quy_dinh():
    return QuyDinh.query.order_by(QuyDinh.id.desc()).first()


# --- UC01: GỌI MÓN ---
def get_phieu_dang_mo_by_ban(ban_id):
    return PhieuGoiMon.query.filter(
        PhieuGoiMon.ban_id == int(ban_id),
        PhieuGoiMon.trang_thai == 'DANG_MO'
    ).first()


def get_or_create_phieu(ban_id, nhan_vien_id):
    phieu = get_phieu_dang_mo_by_ban(ban_id)
    if not phieu:
        phieu = PhieuGoiMon(
            ban_id=int(ban_id),
            nhan_vien_id=nhan_vien_id,
            trang_thai='DANG_MO'
        )
        db.session.add(phieu)
        db.session.commit()
    return phieu


def them_mon_vao_phieu(ban_id, mon_an_id, so_luong, ghi_chu, nhan_vien_id):
    if so_luong <= 0:
        raise ValueError("Số lượng phải lớn hơn 0!")

    mon = MonAn.query.get(int(mon_an_id))
    if not mon or mon.trang_thai != 'CON_BAN':
        raise ValueError("Món ăn không hợp lệ hoặc đã ngừng bán!")

    phieu = get_or_create_phieu(ban_id, nhan_vien_id)
    chi_tiet = ChiTietPhieuGoiMon.query.filter(
        ChiTietPhieuGoiMon.phieu_goi_mon_id == phieu.id,
        ChiTietPhieuGoiMon.mon_an_id == mon.id,
        ChiTietPhieuGoiMon.trang_thai_che_bien == 'CHO'
    ).first()

    if chi_tiet:
        chi_tiet.so_luong += so_luong
        chi_tiet.thanh_tien = chi_tiet.so_luong * chi_tiet.don_gia
        if ghi_chu:
            chi_tiet.ghi_chu = ghi_chu.strip()
    else:
        chi_tiet = ChiTietPhieuGoiMon(
            phieu_goi_mon_id=phieu.id,
            mon_an_id=mon.id,
            so_luong=so_luong,
            don_gia=mon.don_gia,
            ghi_chu=ghi_chu.strip() if ghi_chu else '',
            trang_thai_che_bien='CHO',
            thanh_tien=so_luong * mon.don_gia
        )
        db.session.add(chi_tiet)

    db.session.commit()
    return phieu


def xoa_mon_khoi_phieu(chi_tiet_id):
    ct = ChiTietPhieuGoiMon.query.get(int(chi_tiet_id))
    if not ct:
        raise ValueError("Không tìm thấy món cần xóa!")
    if ct.trang_thai_che_bien != 'NHAP':
        raise ValueError("Chỉ có thể xóa món chưa gửi bếp!")

    db.session.delete(ct)
    db.session.commit()


def xac_nhan_gui_bep(ban_id):
    phieu = get_phieu_dang_mo_by_ban(ban_id)
    if not phieu or not phieu.chi_tiets:
        raise ValueError("Chưa có món nào trong phiếu để gửi bếp!")

    ban = Ban.query.get(int(ban_id))
    ban.trang_thai = 'DANG_PHUC_VU'
    db.session.commit()
    return phieu


# --- UC02: BẾP ---
def load_mon_can_che_bien():
    return ChiTietPhieuGoiMon.query.filter(
        ChiTietPhieuGoiMon.trang_thai_che_bien != 'HOAN_THANH'
    ).order_by('id').all()


def cap_nhat_trang_thai_mon(chi_tiet_id, trang_thai):
    ct = ChiTietPhieuGoiMon.query.get(int(chi_tiet_id))
    if not ct:
        raise ValueError("Không tìm thấy món cần cập nhật!")

    ct.trang_thai_che_bien = trang_thai
    if trang_thai == 'HOAN_THANH':
        tb = ThongBao(
            noi_dung=f"Món {ct.mon_an.ten_mon} (SL: {ct.so_luong}) - Bàn {ct.phieu_goi_mon.ban.so_ban} đã hoàn thành!",
            chi_tiet_id=ct.id,
            nguoi_nhan_id=ct.phieu_goi_mon.nhan_vien_id
        )
        db.session.add(tb)

    db.session.commit()
    return ct


def load_thong_bao_chua_doc(nhan_vien_id):
    return ThongBao.query.filter(
        ThongBao.nguoi_nhan_id == nhan_vien_id,
        ThongBao.da_doc == False
    ).order_by(ThongBao.thoi_gian.desc()).all()


def danh_dau_da_doc_thong_bao(thong_bao_id):
    tb = ThongBao.query.get(int(thong_bao_id))
    if tb:
        tb.da_doc = True
        db.session.commit()
    return tb


# --- UC03: THANH TOÁN ---
def load_phieu_chua_thanh_toan():
    return PhieuGoiMon.query.filter(
        PhieuGoiMon.trang_thai == 'DANG_MO'
    ).order_by('id').all()


def get_phieu_by_id(phieu_id):
    return PhieuGoiMon.query.get(int(phieu_id))


def get_hoa_don_by_id(hoa_don_id):
    return HoaDon.query.get(int(hoa_don_id))


def thanh_toan_phieu(phieu_id, nhan_vien_id):
    phieu = PhieuGoiMon.query.get(int(phieu_id))
    if not phieu or phieu.trang_thai != 'DANG_MO':
        raise ValueError("Không có hóa đơn cần thanh toán cho bàn này!")
    if not phieu.chi_tiets:
        raise ValueError("Phiếu gọi món chưa có món ăn nào!")

    qd = get_quy_dinh()
    ket_qua = utils.tinh_hoa_don(phieu.chi_tiets, qd)

    hd = HoaDon(
        tong_tien_mon=ket_qua['tong_tien_mon'],
        tien_giam_gia=ket_qua['tien_giam_gia'],
        tien_vat=ket_qua['tien_vat'],
        tong_thanh_toan=ket_qua['tong_thanh_toan'],
        phieu_goi_mon_id=phieu.id,
        nhan_vien_id=nhan_vien_id,
        quy_dinh_id=qd.id
    )
    phieu.trang_thai = 'DA_THANH_TOAN'
    phieu.ban.trang_thai = 'TRONG'

    db.session.add(hd)
    db.session.commit()
    return hd


# --- ĐĂNG NHẬP & ĐĂNG KÝ ---
def authenticate(username, password):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())
    return NhanVien.query.filter(
        NhanVien.username == username.strip(),
        NhanVien.password == password,
        NhanVien.dang_hoat_dong == True
    ).first()


def get_user_by_id(id):
    return NhanVien.query.get(id)


def get_user_by_username(username):
    return NhanVien.query.filter(NhanVien.username == username.strip()).first()


def add_user(ho_ten, username, password):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())
    vai_tro = VaiTro.query.filter(VaiTro.ma_vai_tro == 'PHUC_VU').first()
    if not vai_tro:
        raise ValueError("Chưa có vai trò PHUC_VU trong cơ sở dữ liệu!")

    u = NhanVien(
        ho_ten=ho_ten.strip(),
        username=username.strip(),
        password=password,
        vai_tro_id=vai_tro.id,
        dang_hoat_dong=False
    )
    db.session.add(u)
    db.session.commit()
    return u


# --- UC04: THỐNG KÊ - BÁO CÁO ---
def count_mon_an_by_nhom():
    return (db.session.query(NhomMon.id, NhomMon.ten_nhom, func.count(MonAn.id))
            .join(MonAn, MonAn.nhom_mon_id == NhomMon.id, isouter=True)
            .group_by(NhomMon.id).all())


def stats_doanh_thu(ngay=None, thang=None):
    query = db.session.query(
        func.date(HoaDon.ngay_thanh_toan),
        func.count(HoaDon.id),
        func.sum(HoaDon.tong_thanh_toan)
    )
    if ngay:
        query = query.filter(func.date(HoaDon.ngay_thanh_toan) == ngay)
    elif thang:
        nam, th = thang.split('-')
        query = query.filter(
            func.extract('year', HoaDon.ngay_thanh_toan) == int(nam),
            func.extract('month', HoaDon.ngay_thanh_toan) == int(th)
        )
    return query.group_by(func.date(HoaDon.ngay_thanh_toan)).order_by(func.date(HoaDon.ngay_thanh_toan)).all()


def stats_mon_ban_chay(ngay=None, thang=None):
    query = (db.session.query(MonAn.id, MonAn.ten_mon, func.sum(ChiTietPhieuGoiMon.so_luong))
             .join(ChiTietPhieuGoiMon, ChiTietPhieuGoiMon.mon_an_id == MonAn.id)
             .join(PhieuGoiMon, ChiTietPhieuGoiMon.phieu_goi_mon_id == PhieuGoiMon.id)
             .join(HoaDon, HoaDon.phieu_goi_mon_id == PhieuGoiMon.id))
    if ngay:
        query = query.filter(func.date(HoaDon.ngay_thanh_toan) == ngay)
    elif thang:
        nam, th = thang.split('-')
        query = query.filter(
            func.extract('year', HoaDon.ngay_thanh_toan) == int(nam),
            func.extract('month', HoaDon.ngay_thanh_toan) == int(th)
        )
    return query.group_by(MonAn.id).order_by(func.sum(ChiTietPhieuGoiMon.so_luong).desc()).all()