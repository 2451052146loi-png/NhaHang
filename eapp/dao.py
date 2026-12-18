from eapp.models import NhomMon, MonAn, NhanVien, Ban, PhieuGoiMon, ChiTietPhieuGoiMon, HoaDon
from eapp import app, db
import hashlib
from sqlalchemy import func


def load_nhom_mon():
    return NhomMon.query.order_by('id').all()


def load_mon_an(kw=None, nhom_mon_id=None, page=1):
    query = MonAn.query

    if kw:
        query = query.filter(MonAn.ten_mon.contains(kw))

    if nhom_mon_id:
        query = query.filter(MonAn.nhom_mon_id == int(nhom_mon_id))

    page_size = app.config['PAGE_SIZE']
    start = (page - 1) * page_size

    return query.order_by('id').slice(start, start + page_size).all()


def count_mon_an():
    return MonAn.query.count()


def load_ban():
    return Ban.query.order_by('id').all()


def load_mon_can_che_bien():
    return ChiTietPhieuGoiMon.query.filter(
        ChiTietPhieuGoiMon.trang_thai_che_bien != 'HOAN_THANH'
    ).order_by('id').all()


def load_phieu_chua_thanh_toan():
    return PhieuGoiMon.query.filter(
        PhieuGoiMon.trang_thai == 'DANG_MO'
    ).order_by('id').all()


def authenticate(username, password):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())
    return NhanVien.query.filter(
        NhanVien.username == username.strip(),
        NhanVien.password == password,
        NhanVien.dang_hoat_dong == True
    ).first()


def get_user_by_id(id):
    return NhanVien.query.get(id)


def count_mon_an_by_nhom():
    return (db.session.query(NhomMon.id, NhomMon.ten_nhom, func.count(MonAn.id))
            .join(MonAn, MonAn.nhom_mon_id == NhomMon.id, isouter=True)
            .group_by(NhomMon.id).all())


def stats_mon_ban_chay():
    return (db.session.query(MonAn.id, MonAn.ten_mon, func.sum(ChiTietPhieuGoiMon.so_luong))
            .join(ChiTietPhieuGoiMon, ChiTietPhieuGoiMon.mon_an_id == MonAn.id)
            .group_by(MonAn.id)
            .order_by(func.sum(ChiTietPhieuGoiMon.so_luong).desc()).all())


def stats_doanh_thu():
    return (db.session.query(func.date(HoaDon.ngay_thanh_toan), func.count(HoaDon.id), func.sum(HoaDon.tong_thanh_toan))
            .group_by(func.date(HoaDon.ngay_thanh_toan)).all())