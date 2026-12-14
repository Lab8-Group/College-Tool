from flask import redirect, url_for
from flask_admin import Admin as FlaskAdmin
from flask_admin.theme import Bootstrap4Theme
from flask_admin.contrib.sqla import ModelView
from wtforms import PasswordField
from wtforms.validators import InputRequired
from flask_jwt_extended import verify_jwt_in_request, get_jwt
from users import db, Student, Teacher, Admin, Course, Enrollment



class SecureView(ModelView):
    
    column_exclude_list = ['hash_password'] 
    form_excluded_columns = ['hash_password'] 

    def is_accessible(self):
        try:
            verify_jwt_in_request(locations=["cookies"])
            return get_jwt().get("role") == "admin"
        except Exception:
            return False

    def inaccessible_callback(self, name, **kwargs):
        return redirect("/")

class UserView(SecureView):
    
    form_extra_fields = {
        "password": PasswordField("Password")  
    }

    def create_form(self, obj=None):
        form = super().create_form(obj)
        form.password.validators = (*form.password.validators, InputRequired())
        return form

    def on_model_change(self, form, model, is_created):
        if form.password.data:
            model.set_password(form.password.data)

class CourseView(SecureView):
    form_excluded_columns = ("enrollments",)

    def on_model_change(self, form, model, is_created):
        excess_count = len(model.enrollments) - model.max
        if excess_count <= 0:
            return

        newest_enrollments = sorted(
            model.enrollments,
            key=lambda enrollment: (enrollment.enrolled_at, enrollment.student_id),
            reverse=True,
        )[:excess_count]
        for enrollment in newest_enrollments:
            model.enrollments.remove(enrollment)


def init_admin(app):
    theme = Bootstrap4Theme(base_template="admin/portal_base.html")
    admin_panel = FlaskAdmin(app, name="WVC School Portal", theme=theme)
    admin_panel.add_view(UserView(Student, db.session, endpoint="students"))
    admin_panel.add_view(UserView(Teacher, db.session, endpoint="teachers"))
    admin_panel.add_view(UserView(Admin, db.session, endpoint="admin_users"))
    admin_panel.add_view(CourseView(Course, db.session, endpoint="courses"))
    admin_panel.add_view(SecureView(Enrollment, db.session, name="Enrollments", endpoint="enrollments"))