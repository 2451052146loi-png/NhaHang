from flask_admin.contrib.sqla import ModelView
from flask_admin import BaseView, expose, Admin, AdminIndexView
from wtforms.fields.numeric import FloatField
from flask_login import logout_user, current_user
from flask import redirect

from eapp.models import NhomMon, MonAn, Ban, QuyDinh
from eapp import app, db, dao


class MyAdminIndexView(AdminIndexView):
    @expose('/')
    def index(self):
        return self.render('admin/index.html', stats=dao.count_mon_an_by_nhom())


admin = Admin(app=app, name="Quản lý Nhà hàng", index_view=MyAdminIndexView())


class AdminView(ModelView):
    def is_accessible(self) -> bool:
        return current_user.is_authenticated and current_user.vai_tro.ma_vai_tro == 'QUAN_TRI'


class BaseAdminView(BaseView):
    def is_accessible(self) -> bool:
        return current_user.is_authenticated


class MonAnView(AdminView):
    column_list = ['id', 'ten_mon', 'don_gia', 'trang_thai', 'nhom_mon_id']
    column_searchable_list = ['ten_mon']
    can_export = True
    edit_modal = True
    column_editable_list = ['ten_mon']
    column_filters = ['ten_mon', 'don_gia']
    form_overrides = {
        'don_gia': FloatField
    }


class StatsView(BaseAdminView):
    def is_accessible(self) -> bool:
        return current_user.is_authenticated and current_user.vai_tro.ma_vai_tro in ['QUAN_TRI', 'QUAN_LY']

    @expose('/')
    def index(self):
        return self.render('admin/stats.html',
                           doanh_thu=dao.stats_doanh_thu(),
                           mon_ban_chay=dao.stats_mon_ban_chay())


class LogoutView(BaseAdminView):
    @expose('/')
    def index(self):
        logout_user()
        return redirect('/admin')


admin.add_view(AdminView(NhomMon, db.session, name='Nhóm món'))
admin.add_view(MonAnView(MonAn, db.session, name='Món ăn'))
admin.add_view(AdminView(Ban, db.session, name='Bàn'))
admin.add_view(AdminView(QuyDinh, db.session, name='Quy định'))
admin.add_view(StatsView(name='Thống kê - Báo cáo'))
admin.add_view(LogoutView(name='Đăng xuất'))