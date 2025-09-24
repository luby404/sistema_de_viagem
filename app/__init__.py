from flask import Flask

from app.admin import init_admin
from app.login import ini_login

from app.models import (
    db,
    Usuario,
    Motoristas,
    Rotas,
    Passagens,
    Onibus,
    Viagem
)
from flask_babel import Babel
import pytz

from app.routes import routes

app = Flask(__name__)
app.secret_key = "asdmasdlasnas ls jsdhksdlsankdlf sakdj dfnasdçamS dsdflndf scsd fçsamfçsjdfçsamd "
app.config["FLASK_ADMIN_SWATCH"] = "pulse"

# configurando o flask babel
app.config['BABEL_DEFAULT_LOCALE'] = 'pt'       # português
app.config['BABEL_DEFAULT_TIMEZONE'] = 'Africa/Luanda'  # fuso horário de Angola


# configurar idionma
babel = Babel(app)



app.register_blueprint(routes)

db.connect()
db.create_tables([
    Usuario,
    Motoristas,
    Rotas,
    Passagens,
    Onibus,
    Viagem
])

user_created = Usuario.create_user(
    nome="admin",
    email="admin@gmail.com",
    senha="admin",
    tipo="administrador"
)

print("usuario status:", user_created)

ini_login(app)
init_admin(app)