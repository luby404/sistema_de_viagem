from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    make_response
)

from app.models import (
    Usuario,
    Viagem,
    Passagens,
)

from datetime import datetime

from flask_login import login_user, current_user, logout_user, login_required

# dados do ...
from jinja2 import Environment, FileSystemLoader
from xhtml2pdf import pisa
from io import BytesIO
import datetime

routes = Blueprint("routes", __name__)


@routes.route("/")
@routes.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email").strip()
        senha = request.form.get("senha").strip()
        try:
            user = Usuario.get(Usuario.email == email)
            if user.check_password(senha):
                login_user(user)
                if user.tipo in ["administrador", "gestor"]: return redirect(url_for("admin.index"))
                elif user.tipo in ["vendedor"]: return redirect(url_for("routes.vendedor"))
                else: return "o tipo de usuario não existe"
            else:
                flash("Usuário ou senha incorretos.")
        except:
            flash("Usuário ou senha incorretos.")


    return render_template("login.html")


@routes.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("routes.login"))

@routes.route("/vendedor")
@login_required
def vendedor():

    # Filtrar
    destino = request.args.get("destino")

    class Dados:

        viagen_lista_model = Viagem.select().where(Viagem.status == "pendente")

        lista_select = [
            viagen.rota.destino
            for viagen in viagen_lista_model
        ]

        lista_viagem:list = list(filter(
                lambda x: x[1] == destino,  # aqui retorna True/False
                [
                    (
                        viagen.rota.origem,
                        viagen.rota.destino,
                        viagen.onibus.capacidade - Passagens.select().where(Passagens.viagem == viagen.id).count(), # vagas
                        f"{viagen.rota.preco:,.2f}-Kz".replace(",", " ").replace(".", ",").replace("-", " "),
                        viagen.data_hora,
                        viagen.id,
                    )
                    for viagen in viagen_lista_model
                ]
            )) if destino else [
            (
                viagen.rota.origem,  
                viagen.rota.destino,  
                viagen.onibus.capacidade - Passagens.select().where(Passagens.viagem == viagen.id).count(), # vagas  
                f"{viagen.rota.preco:,.2f}-Kz".replace(",", " ").replace(".", ",").replace("-", " "),
                viagen.data_hora,  
                viagen.id,  
            ) 
            for viagen in viagen_lista_model
        ]

        total = viagen_lista_model.count()
    return render_template("vendedor.html", dados=Dados)

# adicionar nova viagem



@routes.route("/new_viagen", methods=["GET", "POST"])
@login_required
def new_viagen():

    id = request.args.get("id")

    if request.method == "POST":
        nome     = request.form.get("nome")
        telefone = request.form.get("telefone")

        # verificar se o onibus vinculado a viagem ainda tem vagas
        _viagen = Viagem.get_by_id(id)
        vagas = _viagen.onibus.capacidade - Passagens.select().where(Passagens.viagem == id).count()

        if vagas > 0:

            Passagens.create(
                viagem=_viagen,
                passageiro_nome=nome,
                passageiro_telefone=telefone,
                pago=True,
                preco=_viagen.rota.preco
            )

            flash("Venda de bilhete finalizada com sucesso!", category="sucess")
            #return redirect(url_for("routes.recibo"))
        else:
            flash(f"Vagas esgotadas para a sentido: '{_viagen.rota.origem}' para '{_viagen.rota.destino}'", category="erro")

    class _Viagem:
        viagen   = Viagem.get_by_id(id)
        origem   = viagen.rota.origem
        destinho = viagen.rota.destino
        vagas    = viagen.onibus.capacidade - Passagens.select().where(Passagens.viagem == id).count()
        data     = viagen.data_hora
        valor    = f"{viagen.rota.preco:,.2f}-Kz".replace(",", " ").replace(".", ",").replace("-", " ")
        _id       = id
        
        passageiros = [
            (
                p.passageiro_nome,
                p.passageiro_telefone,
                f"{p.viagem.rota.origem} - {p.viagem.rota.destino}",
                f"{p.preco:,.2f}-Kz".replace(",", " ").replace(".", ",").replace("-", " "),
                p.data_create
            )
            for p in Passagens.select().where(Passagens.viagem == _id)
        ][-4:]

    return render_template("modal_new_viagen.html", viagen=_Viagem)


@routes.route("/recibo")
def recibo():
    # --- Dados fictícios ---
    agency = {"name": "Agência Exemplo", "address": "Luanda", "phone": "+244 912 345 678"}
    passenger = {"name": "João Silva", "doc": "TAP: 123456789"}
    items = [
        {"description": "Bilhete Luanda -> Lubango", "amount": "AON 45.000"},
        {"description": "Taxa Embarque", "amount": "AON 1.500"},
    ]
    totals = {"subtotal": "AON 46.500", "tax": None, "total": "AON 46.500"}
    payment = {"method": "Cartão"}
    receipt = {
        "number": "RC-001",
        "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "notes": "Recibo não reembolsável"
    }

    # --- Renderizar template Jinja2 ---
    env = Environment(loader=FileSystemLoader("app/templates"))
    template = env.get_template("recibo.html")
    html = template.render(
        agency=agency, passenger=passenger, items=items,
        totals=totals, payment=payment, receipt=receipt
    )

    return html

    # --- Gerar PDF em memória ---
    pdf_bytes = BytesIO()
    pisa.CreatePDF(html, dest=pdf_bytes)
    pdf_bytes.seek(0)

    # --- Enviar para o navegador ---
    response = make_response(pdf_bytes.read())
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = "inline; filename=recibo.pdf"
    return response

@routes.route("/passageiros")
@login_required
def lista_passageriros():

    _id = request.args.get("id")

    class Dados:
        viagem = Viagem.get_by_id(_id)
        rota = f"{viagem.rota.origem} - {viagem.rota.destino}"
        data = viagem.data_hora
        onibus = viagem.onibus.placa
        motorista = viagem.motorista

        lista_passageiros = [
            (
                p.id,
                p.passageiro_nome,
                p.passageiro_telefone,
                "Pago" if p.pago else "Não pago",
                p.data_create
            )
            for p in Passagens.select().where(Passagens.viagem == _id)

        ]

    return render_template("lista_passageiro.html", dados=Dados)


