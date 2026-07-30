"""Popula banco com dados iniciais"""
from extensions import db
from models import UsuarioTI, Area, Fabricante, Modelo
from config import Config


def popular_dados_iniciais():
    # ÁREAS (40)
    areas_data = [
        ('Marketing', 'MK'), ('Financeiro', 'FI'), ('Appspace', 'AP'),
        ('Growth', 'GR'), ('Jurídico', 'JU'), ('Licença', 'LI'),
        ('Arquitetura', 'AQ'), ('Pós Vendas', 'PV'), ('Contas a Receber', 'CR'),
        ('Comercial', 'CO'), ('CS', 'CS'), ('RI', 'RI'),
        ('Operações', 'OP'), ('Compras', 'CP'), ('Novos Negócios', 'NN'),
        ('Controladoria', 'CT'), ('Dados', 'DA'), ('Recrutamento e Seleção e DP', 'RH'),
        ('RO', 'RO'), ('COO', 'CC'), ('Implantação', 'IM'),
        ('Tech (TI)', 'TI'), ('Expansão', 'EX'), ('Ocupação', 'OC'),
        ('Pessoas e Cultura', 'PC'), ('QA', 'QA'), ('Trade Marketing', 'TM'),
        ('Expansão Franquia', 'EF'), ('Farmer', 'FR'), ('Produto', 'PR'),
        ('Capital Markets', 'CM'), ('Designer', 'DS'), ('CX', 'CX'),
        ('Entrega', 'EN'), ('B2C', 'B2'), ('Mercado Primário', 'MP'),
        ('Franquia', 'FQ'), ('Sales Ops', 'SO'), ('Eventos', 'EV'),
        ('Expertise', 'EP'),
    ]
    
    for nome, sigla in areas_data:
        if not Area.query.filter_by(sigla=sigla).first():
            db.session.add(Area(nome=nome, sigla=sigla))
    db.session.commit()
    print(f'✅ {len(areas_data)} áreas cadastradas')
    
    # FABRICANTES (4)
    fabricantes_data = ['Lenovo', 'Dell', 'Avell', 'Mac']
    fab_map = {}
    for nome in fabricantes_data:
        fab = Fabricante.query.filter_by(nome=nome).first()
        if not fab:
            fab = Fabricante(nome=nome)
            db.session.add(fab)
            db.session.flush()
        fab_map[nome] = fab
    db.session.commit()
    print(f'✅ {len(fabricantes_data)} fabricantes cadastrados')
    
    # MODELOS (13)
    modelos_data = [
        ('20N9A01GBR', 'Lenovo'), ('20RBS88P00', 'Lenovo'),
        ('20TB0003BO', 'Lenovo'), ('20TB001MBO', 'Lenovo'),
        ('20TB0024BO', 'Lenovo'), ('20TBS7W900', 'Lenovo'),
        ('20TBS86C00', 'Lenovo'), ('21DDS8BX00', 'Lenovo'),
        ('21E4001GBO', 'Lenovo'), ('INSPIRON155510', 'Dell'),
        ('VOSTRO5402', 'Dell'), ('STORMGO', 'Avell'),
        ('M1Pro', 'Mac'),
    ]
    for nome_modelo, nome_fab in modelos_data:
        fab = fab_map[nome_fab]
        existe = Modelo.query.filter_by(nome=nome_modelo, fabricante_id=fab.id).first()
        if not existe:
            db.session.add(Modelo(nome=nome_modelo, fabricante_id=fab.id))
    db.session.commit()
    print(f'✅ {len(modelos_data)} modelos cadastrados')
    
    # ADMIN
    admin = UsuarioTI.query.filter_by(email=Config.ADMIN_EMAIL).first()
    if not admin:
        admin = UsuarioTI(
            nome=Config.ADMIN_NOME,
            email=Config.ADMIN_EMAIL,
            is_admin=True,
            ativo=True,
            primeiro_login=True
        )
        admin.set_senha(Config.ADMIN_SENHA_INICIAL)
        db.session.add(admin)
        db.session.commit()
        print(f'✅ Admin criado: {Config.ADMIN_EMAIL}')
        print(f'   Senha temporária: {Config.ADMIN_SENHA_INICIAL}')
    else:
        print(f'ℹ️  Admin já existe: {Config.ADMIN_EMAIL}')
    
    print('\n🎉 Banco de dados populado com sucesso!')
