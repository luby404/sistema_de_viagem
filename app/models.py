from peewee import *
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SqliteDatabase("banco.db")


class BaseModel(Model, UserMixin):
    data_create = DateTimeField(default=datetime.now)
    data_update = DateTimeField(default=datetime.now)
    is_ative = BooleanField(default=True)

    def save(self, *args, **kwargs):
        self.data_update = datetime.now()
        return super().save(*args, **kwargs)

    class Meta:
        database = db


class Usuario(BaseModel):  # dados dos usuários
    nome = CharField(unique=True, verbose_name="Nome")
    email = CharField(unique=True, verbose_name="Email")
    senha = CharField()

    TIPO_CHOICES = [
        ("gestor", "Gestor"),
        ("administrador", "Administrador"),
        ("vendedor", "Vendedor"),
    ]
    tipo = CharField(choices=TIPO_CHOICES)

    def set_password(self, password):
        self.senha = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.senha, password)
    
    @classmethod
    def create_user(cls, nome:str, email:str, senha:str, tipo:str):
        try:
            cls.create(
                nome=nome,
                email=email,
                senha=generate_password_hash(senha),
                tipo=tipo
            )
            return True
        except Exception as e:
            print("erro:", e)
            return False

    def __str__(self):
        return self.nome


class Motoristas(BaseModel):  # dados dos motoristas
    nome     = CharField(unique=True, verbose_name="Nome do Motorista")
    telefone = CharField(unique=True, verbose_name="Telefone do Motorista")
    carta    = CharField(unique=True, verbose_name="Carta do Motorista")
    nif      = CharField(unique=True, verbose_name="Nif do Motorista")

    def __str__(self):
        return self.nome


class Onibus(BaseModel):
    placa = CharField(unique=True)
    modelo = CharField()
    capacidade = IntegerField()

    STATUS_CHOICES = [
        ("manutencao", "Manutenção"),
        ("ativo", "Ativo"),
    ]
    status = CharField(default="ativo", choices=STATUS_CHOICES)

    def __str__(self):
        return self.placa


class Rotas(BaseModel):
    origem = CharField(verbose_name="Origem")
    destino = CharField(verbose_name="Destino")
    preco = DecimalField(max_digits=16, decimal_places=2, verbose_name="Preço")

    # no fututo o tipo de viagem/rota: provincial ou inter provincial

    def __str__(self):
        return f"{self.origem} - {self.destino}"


class Viagem(BaseModel):
    rota      = ForeignKeyField(Rotas, backref="rota")
    motorista = ForeignKeyField(Motoristas, backref="Motorista")
    onibus    = ForeignKeyField(Onibus, backref="onibus", verbose_name="veiculo")

    STATUS_CHOICES = [
        ("pendente", "Pendente"),
        ("em_andamento", "Em andamento"),
        ("concluido", "Concluído"),
        ("cancelada", "Cancelada"),
    ]
    status    = CharField(default="pendente", choices=STATUS_CHOICES)

    data_hora = DateTimeField()  # data e hora da viagem

    def __str__(self):
        return f"de '{self.rota.origem}' para '{self.rota.destino}'"



class Passagens(BaseModel):
    viagem = ForeignKeyField(Viagem, backref="viagem")

    passageiro_nome     = CharField(verbose_name="Nome do Passageiro")
    passageiro_telefone = CharField(verbose_name="Telefone do Passageiro")
    pago                = BooleanField(default=True)  # Pago
    preco               = DecimalField(max_digits=16, decimal_places=2, verbose_name="Preço")
    #chave = CharField(null=True)  # chave do código QR ou de barras

    def __str__(self):
        return f"Passagem - {self.passageiro_nome}"


