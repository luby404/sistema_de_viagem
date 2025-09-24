from flask import Flask
from flask_login import LoginManager

from app.models import Usuario

login_maneger = LoginManager()

login_maneger.login_view = "routes.login"
login_maneger.login_message = "No momento você não esta logado."

@login_maneger.user_loader
def user_loader(user_id):
    return Usuario.get_by_id(user_id)


def ini_login(app:Flask):
    login_maneger.init_app(app)
