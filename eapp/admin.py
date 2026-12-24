from flask_admin import Admin, AdminIndexView, BaseView, expose
from flask_admin.contrib.sqla import ModelView
from eapp import app, db
from flask_login import logout_user, current_user
from flask import redirect
from eapp.models import User, UserRoleEnum
from flask_admin.menu import MenuLink

class MyAdminIndexView(AdminIndexView):
    @expose('/')
    def index(self):
        return self.render('admin/index.html')


admin = Admin(app=app, name="Quản lý Nhà hàng", index_view=MyAdminIndexView())

class AdminOnly:
    def is_accessible(self):
        return current_user.is_authenticated and current_user.user_role == UserRoleEnum.ADMIN

    def inaccessible_callback(self, name, **kwargs):
        return redirect('/' if current_user.is_authenticated else '/login')


class MyAdminIndexView(AdminOnly, AdminIndexView):
    @expose('/')
    def index(self):
        return self.render('admin/index.html')


class UserView(AdminOnly, ModelView):
    can_create = False      # tạo qua /register để mật khẩu được băm
    column_list = ['id', 'name', 'username', 'user_role']
    column_searchable_list = ['name', 'username']
    form_columns = ['name', 'username', 'user_role']


class StatsView(AdminOnly, BaseView):
    @expose('/')
    def index(self):
        return self.render('admin/stats.html')

class MealView(AdminOnly, BaseView):
    @expose('/')
    def index(self):
        return self.render('admin/meal.html')

class TableView(AdminOnly, BaseView):
    @expose('/')
    def index(self):
        return self.render('admin/table.html')

class RuleView(AdminOnly, BaseView):
    @expose('/')
    def index(self):
        return self.render('admin/rule.html')

class RuleView(AdminOnly, BaseView):
    @expose('/')
    def index(self):
        return self.render('admin/rule.html')

class MealTypeView(AdminOnly, BaseView):
    @expose('/')
    def index(self):
        return self.render('admin/mealtype.html')

admin.add_view(MealTypeView(name='Nhóm món', endpoint='mealtype'))
admin.add_view(MealView(name='Món ăn', endpoint='meal'))
admin.add_view(TableView(name='Bàn', endpoint='table'))
admin.add_view(RuleView(name='Quy định', endpoint='rule'))
admin.add_view(UserView(User, db.session, name='Nhân Viên'))
admin.add_view(StatsView(name='Thống kê - Báo Cáo', endpoint='stats'))
admin.add_link(MenuLink(name='Tạo tài khoản', url='/register'))
admin.add_link(MenuLink(name='Đăng xuất', url='/logout'))

