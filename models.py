"""
Modelos do banco de dados - Sistema de Inventário Housi
"""
from datetime import datetime
from flask_login import UserMixin
from extensions import db
import bcrypt


class UsuarioTI(UserMixin, db.Model):
    __tablename__ = 'usuarios_ti'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False, index=True)
    senha_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    ativo = db.Column(db.Boolean, default=True, nullable=False)
    primeiro_login = db.Column(db.Boolean, default=True, nullable=False)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    ultimo_acesso = db.Column(db.DateTime)
    
    movimentacoes = db.relationship('HistoricoMovimentacao', backref='usuario_ti', lazy='dynamic')
    
    def set_senha(self, senha):
        self.senha_hash = bcrypt.hashpw(senha.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def verificar_senha(self, senha):
        return bcrypt.checkpw(senha.encode('utf-8'), self.senha_hash.encode('utf-8'))


class Area(db.Model):
    __tablename__ = 'areas'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), unique=True, nullable=False)
    sigla = db.Column(db.String(5), unique=True, nullable=False)
    ativa = db.Column(db.Boolean, default=True, nullable=False)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    
    colaboradores = db.relationship('Colaborador', backref='area', lazy='dynamic')


class Colaborador(db.Model):
    __tablename__ = 'colaboradores'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False, index=True)
    email = db.Column(db.String(200), unique=True, nullable=False, index=True)
    area_id = db.Column(db.Integer, db.ForeignKey('areas.id'), nullable=False)
    status = db.Column(db.String(20), default='Ativo', nullable=False)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    ativos = db.relationship('Ativo', backref='colaborador', lazy='dynamic', foreign_keys='Ativo.colaborador_id')


class Fabricante(db.Model):
    __tablename__ = 'fabricantes'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), unique=True, nullable=False)
    ativo = db.Column(db.Boolean, default=True, nullable=False)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    
    modelos = db.relationship('Modelo', backref='fabricante', lazy='dynamic')


class Modelo(db.Model):
    __tablename__ = 'modelos'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    fabricante_id = db.Column(db.Integer, db.ForeignKey('fabricantes.id'), nullable=False)
    ativo = db.Column(db.Boolean, default=True, nullable=False)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('nome', 'fabricante_id', name='uk_modelo_fabricante'),)


class Ativo(db.Model):
    __tablename__ = 'ativos'
    
    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(20), nullable=False)
    numero_serie = db.Column(db.String(100), unique=True, nullable=False, index=True)
    fabricante_id = db.Column(db.Integer, db.ForeignKey('fabricantes.id'), nullable=False)
    modelo_id = db.Column(db.Integer, db.ForeignKey('modelos.id'), nullable=False)
    hostname = db.Column(db.String(50), nullable=True)  # PODE ser vazio em estoque
    colaborador_id = db.Column(db.Integer, db.ForeignKey('colaboradores.id'), nullable=True)
    possui_celular = db.Column(db.Boolean, default=False, nullable=False)
    numero_linha = db.Column(db.String(20))
    status = db.Column(db.String(20), default='Estoque', nullable=False)
    termo_responsabilidade = db.Column(db.Boolean, default=False, nullable=False)
    observacoes = db.Column(db.Text)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    fabricante = db.relationship('Fabricante', backref='ativos')
    modelo = db.relationship('Modelo', backref='ativos')
    historicos = db.relationship('HistoricoMovimentacao', backref='ativo', lazy='dynamic', cascade='all, delete-orphan')


class HistoricoMovimentacao(db.Model):
    __tablename__ = 'historico_movimentacao'
    
    id = db.Column(db.Integer, primary_key=True)
    ativo_id = db.Column(db.Integer, db.ForeignKey('ativos.id'), nullable=False)
    usuario_ti_id = db.Column(db.Integer, db.ForeignKey('usuarios_ti.id'), nullable=False)
    colaborador_anterior_id = db.Column(db.Integer, db.ForeignKey('colaboradores.id'), nullable=True)
    colaborador_novo_id = db.Column(db.Integer, db.ForeignKey('colaboradores.id'), nullable=True)
    status_anterior = db.Column(db.String(20))
    status_novo = db.Column(db.String(20))
    tipo_movimentacao = db.Column(db.String(50))
    observacao = db.Column(db.Text)
    data_hora = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    colaborador_anterior = db.relationship('Colaborador', foreign_keys=[colaborador_anterior_id])
    colaborador_novo = db.relationship('Colaborador', foreign_keys=[colaborador_novo_id])
