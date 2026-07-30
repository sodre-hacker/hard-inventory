"""
Sistema de Inventário de TI - Housi
Versão Cloud-Ready (Azure App Service + PostgreSQL)
"""
import os
from dotenv import load_dotenv

# Carrega .env (em produção, Azure usa variáveis do App Service)
load_dotenv()

from flask import Flask, redirect, url_for, request
from flask_login import current_user
from config import Config
from extensions import db, login_manager
from models import UsuarioTI


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # ============ FORÇAR HTTPS EM PRODUÇÃO ============
    if Config.AMBIENTE == 'producao':
        @app.before_request
        def forcar_https():
            if request.headers.get('X-Forwarded-Proto') == 'http':
                url = request.url.replace('http://', 'https://', 1)
                return redirect(url, code=301)
    
    # Inicializa extensões
    db.init_app(app)
    login_manager.init_app(app)
    
    @login_manager.user_loader
    def load_user(user_id):
        return UsuarioTI.query.get(int(user_id))
    
    # Registra blueprints
    from routes import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.colaboradores import colaboradores_bp
    from routes.ativos import ativos_bp
    from routes.admin import admin_bp, historico_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(colaboradores_bp)
    app.register_blueprint(ativos_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(historico_bp)
    
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard.index'))
        return redirect(url_for('auth.login'))
    
    # ============ HEALTH CHECK PRO AZURE ============
    @app.route('/health')
    def health():
        """Endpoint pro Azure monitorar se o app tá vivo"""
        return {'status': 'ok', 'ambiente': Config.AMBIENTE}, 200
    
    # Cria tabelas e popula dados iniciais
    with app.app_context():
        db.create_all()
        from seed import popular_dados_iniciais
        popular_dados_iniciais()
    
    return app


# Pro Gunicorn (produção) - importa "app" do módulo
app = create_app()


if __name__ == '__main__':
    print('\n' + '='*60)
    print('  🖥️  SISTEMA DE INVENTÁRIO DE TI - HOUSI')
    print(f'  📍 Ambiente: {Config.AMBIENTE.upper()}')
    print('='*60)
    if Config.AMBIENTE == 'desenvolvimento':
        print('  🌐 Local: http://localhost:5000')
        print(f'  👤 Login:  {Config.ADMIN_EMAIL}')
        print(f'  🔑 Senha:  {Config.ADMIN_SENHA_INICIAL}')
    else:
        print('  ☁️  Produção: Verifique URL do Azure')
    print('='*60 + '\n')
    
    # Em desenvolvimento usa servidor Flask
    # Em produção, Azure usa Gunicorn (via startup command)
    app.run(
        debug=Config.AMBIENTE == 'desenvolvimento',
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000))
    )
