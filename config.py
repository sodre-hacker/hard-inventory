"""
Configuração - Sistema de Inventário Housi
Suporta SQLite (local) e PostgreSQL (Azure)
"""
import os
from datetime import timedelta


class Config:
    """Configuração principal do Sistema"""
    
    # ============ SEGURANÇA ============
    # Em produção, SECRET_KEY DEVE vir de variável de ambiente
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'housi-inventario-2026-DEV-ONLY-mude-em-producao'
    
    # ============ AMBIENTE ============
    # 'producao' ou 'desenvolvimento'
    AMBIENTE = os.environ.get('AMBIENTE', 'desenvolvimento')
    
    # ============ BANCO DE DADOS ============
    # No Azure: variável DATABASE_URL será definida automaticamente
    # Local: usa SQLite (arquivo inventario.db)
    DATABASE_URL = os.environ.get('DATABASE_URL')
    
    if DATABASE_URL:
        # PRODUÇÃO (Azure PostgreSQL)
        # Azure às vezes usa "postgres://" mas SQLAlchemy precisa "postgresql://"
        if DATABASE_URL.startswith('postgres://'):
            DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)
        SQLALCHEMY_DATABASE_URI = DATABASE_URL
    else:
        # DESENVOLVIMENTO (SQLite local)
        BASE_DIR = os.path.abspath(os.path.dirname(__file__))
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(BASE_DIR, "inventario.db")}'
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Pool de conexões (essencial em produção pra PostgreSQL)
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,    # Verifica se conexão tá viva antes de usar
        'pool_recycle': 300,      # Recicla conexão a cada 5min
        'pool_size': 10,          # Pool de 10 conexões
        'max_overflow': 20,       # Pode crescer até 30 em pico
    }
    
    # ============ UPLOAD ============
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'csv'}
    
    # ============ SESSÃO ============
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    SESSION_COOKIE_SECURE = AMBIENTE == 'producao'  # HTTPS only em produção
    SESSION_COOKIE_HTTPONLY = True                   # JavaScript não pode acessar
    SESSION_COOKIE_SAMESITE = 'Lax'                  # Proteção CSRF adicional
    
    # ============ EMPRESA ============
    EMPRESA_NOME = 'Housi'
    EMPRESA_DOMINIO = '@housi.com.br'
    HOSTNAME_PREFIXO = 'HSI'
    
    # ============ ADMIN INICIAL ============
    # Em produção, ADMIN_* DEVEM vir de variáveis de ambiente
    ADMIN_NOME = os.environ.get('ADMIN_NOME', 'Danrlei Oliveira')
    ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'danrlei.olikveira@housi.com.br')
    ADMIN_SENHA_INICIAL = os.environ.get('ADMIN_SENHA_INICIAL', 'Housi@123')
