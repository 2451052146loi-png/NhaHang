import hashlib
from eapp import app, db
from eapp.models import VaiTro, NhanVien, QuyDinh, NhomMon, MonAn, Ban

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        if VaiTro.query.count() == 0:
            db.session.add_all([
                VaiTro(ma_vai_tro='PHUC_VU', ten_vai_tro='Nhân viên phục vụ'),
                VaiTro(ma_vai_tro='DAU_BEP', ten_vai_tro='Đầu bếp'),
                VaiTro(ma_vai_tro='THU_NGAN', ten_vai_tro='Thu ngân'),
                VaiTro(ma_vai_tro='QUAN_TRI', ten_vai_tro='Quản trị viên'),
                VaiTro(ma_vai_tro='QUAN_LY', ten_vai_tro='Người quản lý')
            ])
            db.session.commit()

        if NhanVien.query.count() == 0:
            mk = str(hashlib.md5('123456'.encode('utf-8')).hexdigest())
            vt = {v.ma_vai_tro: v.id for v in VaiTro.query.all()}
            db.session.add_all([
                NhanVien(ho_ten='Quản trị viên', username='admin', password=mk, vai_tro_id=vt['QUAN_TRI']),
                NhanVien(ho_ten='Nhân viên phục vụ', username='phucvu', password=mk, vai_tro_id=vt['PHUC_VU']),
                NhanVien(ho_ten='Đầu bếp', username='daubep', password=mk, vai_tro_id=vt['DAU_BEP']),
                NhanVien(ho_ten='Thu ngân', username='thungan', password=mk, vai_tro_id=vt['THU_NGAN']),
                NhanVien(ho_ten='Người quản lý', username='quanly', password=mk, vai_tro_id=vt['QUAN_LY'])
            ])
            db.session.commit()

        if QuyDinh.query.count() == 0:
            db.session.add(QuyDinh(vat=0.1, giam_gia=0.05, muc_ap_dung_giam_gia=500000))
            db.session.commit()

        if NhomMon.query.count() == 0:
            db.session.add_all([
                NhomMon(ten_nhom='Món chính'),
                NhomMon(ten_nhom='Đồ uống')
            ])
            db.session.commit()

        if MonAn.query.count() == 0:
            n1 = NhomMon.query.filter_by(ten_nhom='Món chính').first()
            n2 = NhomMon.query.filter_by(ten_nhom='Đồ uống').first()
            db.session.add_all([
                MonAn(ten_mon='Lẩu hải sản', don_gia=250000, nhom_mon_id=n1.id),
                MonAn(ten_mon='Cơm chiên dương châu', don_gia=85000, nhom_mon_id=n1.id),
                MonAn(ten_mon='Gà nướng mật ong', don_gia=180000, nhom_mon_id=n1.id),
                MonAn(ten_mon='Bò lúc lắc khoai tây', don_gia=165000, nhom_mon_id=n1.id),
                MonAn(ten_mon='Tôm hấp bia', don_gia=195000, nhom_mon_id=n1.id),
                MonAn(ten_mon='Mực xào sa tế', don_gia=145000, nhom_mon_id=n1.id),
                MonAn(ten_mon='Cá diêu hồng chiên xù', don_gia=170000, nhom_mon_id=n1.id),
                MonAn(ten_mon='Nước suối', don_gia=10000, nhom_mon_id=n2.id),
                MonAn(ten_mon='Trà đào cam sả', don_gia=35000, nhom_mon_id=n2.id),
                MonAn(ten_mon='Coca Cola', don_gia=20000, nhom_mon_id=n2.id),
                MonAn(ten_mon='Nước ép cam', don_gia=40000, nhom_mon_id=n2.id)
            ])
            db.session.commit()

        if Ban.query.count() == 0:
            db.session.add_all([
                Ban(so_ban='01'),
                Ban(so_ban='02'),
                Ban(so_ban='03'),
                Ban(so_ban='04'),
                Ban(so_ban='05'),
                Ban(so_ban='06')
            ])
            db.session.commit()