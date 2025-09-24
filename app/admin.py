from flask import (
    Flask,
    redirect,
    url_for,
    request,
    flash,
    make_response
)
from flask_login import current_user 
from flask_admin import Admin, AdminIndexView
from flask_admin.menu import MenuLink
from flask_admin.contrib.peewee import ModelView
from flask_admin import BaseView as BaseView_, expose
from flask_admin.actions import action
 
from datetime import datetime, timedelta

from werkzeug.security import generate_password_hash

from app.models import (
    db,
    Usuario,
    Motoristas,
    Rotas,
    Passagens,
    Onibus,
    Viagem
)


import csv


class IndexAdmin(AdminIndexView):
    def is_accessible(self):
        try: return current_user.tipo in ["administrador", "gestor"] and current_user.is_authenticated
        except: return False
    
    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for("routes.login", next=request.url))
    
    @expose('/')
    def index(self):

        dias_atras = datetime.now() - timedelta(days=7)

        class Dados:
            motoristas  = Motoristas.select().count()
            onibus      = Onibus.select().count()
            rotas       = Rotas.select().count()

            v_pendentes  = Viagem.select().where(Viagem.status == "pendente").count()
            v_concluidas = Viagem.select().where(Viagem.status == "concluido").count()

            lucro = sum(
                [
                    passagen.preco if passagen.viagem.status == "concluido" and passagen.pago  else 0
                    for passagen in Passagens.select().where(
                        Passagens.data_create >= dias_atras
                    )
                ]
            )
            lucro = f"{lucro:,.2f}-Kz".replace(",", " ").replace(".", ",").replace("-", " ")

        return self.render('home.html', dados=Dados)

class BaseView(ModelView):
    page_size = 10
    #can_set_page_size = True
    
    #can_create = False
    #can_edit = False
    #can_delete = False

    create_modal = True
    edit_modal = True
    can_view_details = True
    
    can_export = True
    #export_types = ["csv"]

    column_details_exclude_list = ['data_create', "data_update", "senha", "is_ative" ]

    # remover campos de forms
    form_excluded_columns = ['data_create', 'data_update', "is_ative"]
    column_exclude_list = ['data_create', "data_update", "senha", "is_ative" ]

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for("routes.login", next=request.url))

class UserAdmin(BaseView):
    column_searchable_list = ['nome', 'email', "tipo"]
    #column_filters = ['tipo']

    create_modal_title = "Novo Usuario"

    def on_model_change(self, form, model, is_created):
        model.set_password(model.senha)
        return super().on_model_change(form, model, is_created)

    def is_accessible(self):
        try: return current_user.tipo in ["administrador"] and current_user.is_authenticated
        except: return False
    
class MotoristaAdmin(BaseView):
    column_searchable_list = ['nome']

    def is_accessible(self):
        if current_user.tipo == "gestor":
            self.can_create = False
            self.can_delete = False
            self.can_edit   = False
            
        try: return current_user.tipo in ["administrador", "gestor"] and current_user.is_authenticated
        except: return False
    
class OnibusAdmin(BaseView):
    column_searchable_list = ['placa', 'modelo']


    def is_accessible(self):
        if current_user.tipo == "gestor":
            self.can_create = False
            self.can_delete = False
        elif current_user.tipo == "administrador":
            self.can_create = True
            self.can_delete = True
            
        try: return current_user.tipo in ["administrador", "gestor"] and current_user.is_authenticated
        except: return False
    
    def on_form_prefill(self, form, id):
        if current_user.tipo == "gestor":
            for field in form._fields:
                if field != "status": form._fields[field].render_kw = {"readyonly": True, "disabled": True}
        return super().on_form_prefill(form, id)
    
class RotaAdmin(BaseView):
    column_formatters = {
        "preco": lambda x, c, m, p: f"{m.preco:,.2f}-Kz".replace(",", " ").replace(".", ",").replace("-", " ")
    }

    def is_accessible(self):
        if current_user.tipo == "gestor":
            self.can_create = False
            self.can_edit   = False
            self.can_delete = False

        try: return current_user.tipo in ["administrador", "gestor"] and current_user.is_authenticated
        except: return False

class ViagemAdmin(BaseView):

    @action("passageiros", "Passageiros", "Tem a Certeza que Deseja Gerar a lista de Passageiro?")
    def action_lista_passageiros(self, ids:int):
        if len(ids)> 1: 
            flash("Selecione apenas uma viagem para ver a lista de passageiros!", "warning")
        else:
            print("gerando lista de passageiros id:", ids)
            passages = Passagens.select().where(Passagens.viagem == ids[0])

            print("total de passagens:", passages.count())

            #Fazer um redirect

            #flash("Lista de passageiros gerado com sucesso!", "success")
            return redirect(url_for("routes.lista_passageriros", id=ids[0]))

    def is_accessible(self):
        try: return current_user.tipo in ["administrador", "gestor"] and current_user.is_authenticated
        except: return False
    

class PassagemAdmin(BaseView):
    can_create = False
    column_formatters = {
        "preco": lambda x, c, m, p: f"{m.preco:,.2f}-Kz".replace(",", " ").replace(".", ",").replace("-", " ")
    }

    column_searchable_list = ["passageiro_nome"]
    column_filters = ["id"]
    column_display_pk = True
    can_export = True

    #column_filters = ["viagem data_hora"]
    #filter_converter = ["viagem"]

    def is_visible(self):
        return True
    
    def scaffold_filters(self, name):
        if name == "id":
            from flask_admin.contrib.peewee.filters import IntEqualFilter
            return [IntEqualFilter(column=self.model.id, name="ID")]
        return super().scaffold_filters(name)

    def is_accessible(self):
        try: return current_user.tipo in ["administrador", "gestor"] and current_user.is_authenticated
        except: return False

class VendedorAdmin(BaseView_):
    @expose("/vendedor")
    def index(self):
        return self.render("vendedor.html")



class RelatorioAdmin(BaseView_):
    @expose("/")
    def index(self):
        class Dados:
            ...
        return self.render("relatorio.html", dados=Dados)
    

def init_admin(app:Flask):
    admin = Admin(
        app, 
        name="IyaExpress", 
        template_mode="bootstrap4",
        index_view=IndexAdmin(name="Dashboard")
    )



    admin.add_view(UserAdmin(Usuario))
    admin.add_view(MotoristaAdmin(Motoristas))
    admin.add_view(OnibusAdmin(Onibus))
    admin.add_view(RotaAdmin(Rotas))
    admin.add_view(ViagemAdmin(Viagem))
    admin.add_view(PassagemAdmin(Passagens))


    #admin.add_category(name=Categoria._002)
    #admin.add_view(RelatorioAdmin(name="Vendas")
    
    admin.add_link(MenuLink(name="Vendedor", url="/vendedor"))
    admin.add_link(MenuLink(name="Sair", url="/logout"))

                                                        
    
 

