from sqlalchemy import Column, Integer, Float, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from eapp import db, app
from flask_login import UserMixin
from datetime import datetime


class BaseModel(db.Model):
    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)


class QuyDinh(BaseModel):
    __tablename__ = 'quy_dinh'

    vat = Column(Float, default=0.1)
    giam_gia = Column(Float, default=0.05)
    muc_ap_dung_giam_gia = Column(Float, default=500000)


class VaiTro(BaseModel):
    __tablename__ = 'vai_tro'

    ma_vai_tro = Column(String(20), nullable=False, unique=True)
    ten_vai_tro = Column(String(100), nullable=False)
    nhan_viens = relationship('NhanVien', backref='vai_tro', lazy=True)

    def __str__(self):
        return self.ten_vai_tro


class NhanVien(BaseModel, UserMixin):
    __tablename__ = 'nhan_vien'

    ho_ten = Column(String(100), nullable=False)
    username = Column(String(50), nullable=False, unique=True)
    password = Column(String(255), nullable=False)
    vai_tro_id = Column(Integer, ForeignKey(VaiTro.id), nullable=False)
    dang_hoat_dong = Column(Boolean, default=True)

    def __str__(self):
        return self.ho_ten


class Ban(BaseModel):
    __tablename__ = 'ban'

    so_ban = Column(String(10), nullable=False, unique=True)
    trang_thai = Column(String(20), default='TRONG')
    phieu_goi_mons = relationship('PhieuGoiMon', backref='ban', lazy=True)

    def __str__(self):
        return self.so_ban


class NhomMon(BaseModel):
    __tablename__ = 'nhom_mon'

    ten_nhom = Column(String(100), nullable=False, unique=True)
    mon_ans = relationship('MonAn', backref='nhom_mon', lazy=True)

    def __str__(self):
        return self.ten_nhom


class MonAn(BaseModel):
    __tablename__ = 'mon_an'

    ten_mon = Column(String(150), nullable=False, unique=True)
    don_gia = Column(Float, default=0)
    trang_thai = Column(String(20), default='CON_BAN')
    nhom_mon_id = Column(Integer, ForeignKey(NhomMon.id), nullable=False)

    def __str__(self):
        return self.ten_mon


class PhieuGoiMon(BaseModel):
    __tablename__ = 'phieu_goi_mon'

    ngay_gio_tao = Column(DateTime, default=datetime.now)
    trang_thai = Column(String(20), default='DANG_MO')
    ban_id = Column(Integer, ForeignKey(Ban.id), nullable=False)
    nhan_vien_id = Column(Integer, ForeignKey(NhanVien.id), nullable=False)
    ban_dang_mo = Column(Integer)
    chi_tiets = relationship('ChiTietPhieuGoiMon', backref='phieu_goi_mon', lazy=True)


class ChiTietPhieuGoiMon(BaseModel):
    __tablename__ = 'chi_tiet_phieu_goi_mon'

    phieu_goi_mon_id = Column(Integer, ForeignKey(PhieuGoiMon.id), nullable=False)
    mon_an_id = Column(Integer, ForeignKey(MonAn.id), nullable=False)
    so_luong = Column(Integer, default=1)
    don_gia = Column(Float, default=0)
    ghi_chu = Column(String(255))
    trang_thai_che_bien = Column(String(20), default='CHO')
    thanh_tien = Column(Float, default=0)
    mon_an = relationship('MonAn', lazy=True)


class HoaDon(BaseModel):
    __tablename__ = 'hoa_don'

    ngay_thanh_toan = Column(DateTime, default=datetime.now)
    tong_tien_mon = Column(Float, default=0)
    tien_giam_gia = Column(Float, default=0)
    tien_vat = Column(Float, default=0)
    tong_thanh_toan = Column(Float, default=0)
    phieu_goi_mon_id = Column(Integer, ForeignKey(PhieuGoiMon.id), nullable=False, unique=True)
    nhan_vien_id = Column(Integer, ForeignKey(NhanVien.id), nullable=False)
    quy_dinh_id = Column(Integer, ForeignKey(QuyDinh.id), nullable=False)


class ThongBao(BaseModel):
    __tablename__ = 'thong_bao'

    noi_dung = Column(String(255), nullable=False)
    thoi_gian = Column(DateTime, default=datetime.now)
    da_doc = Column(Boolean, default=False)
    chi_tiet_id = Column(Integer, ForeignKey(ChiTietPhieuGoiMon.id), nullable=False)
    nguoi_nhan_id = Column(Integer, ForeignKey(NhanVien.id), nullable=False)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        import hashlib

        vt1 = VaiTro(ma_vai_tro='PHUC_VU', ten_vai_tro='Nhân viên phục vụ')
        vt2 = VaiTro(ma_vai_tro='DAU_BEP', ten_vai_tro='Đầu bếp')
        vt3 = VaiTro(ma_vai_tro='THU_NGAN', ten_vai_tro='Thu ngân')
        vt4 = VaiTro(ma_vai_tro='QUAN_TRI', ten_vai_tro='Quản trị viên')
        vt5 = VaiTro(ma_vai_tro='QUAN_LY', ten_vai_tro='Người quản lý')
        db.session.add_all([vt1, vt2, vt3, vt4, vt5])
        db.session.commit()

        mk = str(hashlib.md5('123456'.encode('utf-8')).hexdigest())
        u1 = NhanVien(ho_ten='Quản trị viên', username='admin', password=mk, vai_tro_id=vt4.id)
        u2 = NhanVien(ho_ten='Nhân viên phục vụ', username='phucvu', password=mk, vai_tro_id=vt1.id)
        u3 = NhanVien(ho_ten='Đầu bếp', username='daubep', password=mk, vai_tro_id=vt2.id)
        u4 = NhanVien(ho_ten='Thu ngân', username='thungan', password=mk, vai_tro_id=vt3.id)
        u5 = NhanVien(ho_ten='Người quản lý', username='quanly', password=mk, vai_tro_id=vt5.id)
        db.session.add_all([u1, u2, u3, u4, u5])

        qd = QuyDinh(vat=0.1, giam_gia=0.05, muc_ap_dung_giam_gia=500000)
        db.session.add(qd)

        n1 = NhomMon(ten_nhom='Món chính')
        n2 = NhomMon(ten_nhom='Đồ uống')
        db.session.add_all([n1, n2])
        db.session.commit()

        m1 = MonAn(ten_mon='Lẩu hải sản', don_gia=250000, nhom_mon_id=n1.id)
        m2 = MonAn(ten_mon='Nước suối', don_gia=10000, nhom_mon_id=n2.id)
        b1 = Ban(so_ban='01')
        b2 = Ban(so_ban='05')
        db.session.add_all([m1, m2, b1, b2])
        db.session.commit()