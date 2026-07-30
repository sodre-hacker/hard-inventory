# 🖥️ Sistema de Inventário de TI — Housi (Versão Google Cloud)

> **Versão:** 1.1 Cloud-Ready (GCP)
> **Data:** Julho/2026
> **Plataforma:** Google Cloud (Cloud Run + Cloud SQL), com fallback local

---

## ☁️ Sobre Esta Versão

Esta é a versão **Cloud-Ready** do sistema, adaptada para rodar profissionalmente no **Google Cloud Platform**, usando:

- 🐘 **Cloud SQL (PostgreSQL)** — banco profissional ao invés de SQLite
- 🐳 **Cloud Run** — hospedagem serverless em container (via `Dockerfile`)
- 🚀 **Gunicorn** — servidor de produção ao invés do Flask dev
- 🔒 **HTTPS automático e grátis** — gerenciado pelo Google
- 🔐 **Secret Manager** — segredos (senha, chave secreta) fora do código
- 🩺 **Health check** — endpoint `/health` pro Cloud Run monitorar

### ✨ Roda em DOIS ambientes (mesmo código!):

| Ambiente | Banco | Servidor | URL |
|----------|-------|----------|-----|
| 🏠 **Local** (desenvolvimento) | SQLite | Flask dev | http://localhost:5000 |
| ☁️ **GCP** (produção) | Cloud SQL (PostgreSQL) | Gunicorn (Cloud Run) | https://inventario-housi-xxx.run.app |

O sistema continua detectando o ambiente automaticamente pela variável
`DATABASE_URL`, exatamente como na versão Azure — nenhuma mudança de lógica
foi necessária no `config.py`.

---

## 📦 Arquivos Novos (vs. versão Azure)

| Arquivo | Função |
|---------|--------|
| `Dockerfile` | Define a imagem do container pro Cloud Run |
| `.dockerignore` | Evita subir arquivos desnecessários pra imagem |
| `cloudbuild.yaml` | Automatiza build + deploy via Cloud Build |
| `.env.example` | Template de variáveis, com formato de `DATABASE_URL` do Cloud SQL |
| `GUIA_GCP_DEPLOY.md` | Passo-a-passo completo do deploy no GCP |

> ⚠️ `startup.sh` e `runtime.txt` (usados no Azure) não são necessários aqui:
> o `Dockerfile` já cuida de tudo isso.

---

## 🏠 RODAR LOCALMENTE (Desenvolvimento)

```bash
# 1. Criar ambiente virtual
python3 -m venv venv

# 2. Ativar
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows

# 3. Instalar dependências
pip install -r requirements.txt

# 4. (OPCIONAL) Criar .env
cp .env.example .env
# Edite .env e DEIXE DATABASE_URL VAZIO

# 5. Iniciar
python3 app.py

# 6. Acessar
# http://localhost:5000
```

---

## ☁️ DEPLOY NO GOOGLE CLOUD (Produção)

Veja o documento **`GUIA_GCP_DEPLOY.md`** para o passo-a-passo completo!

### Resumo:

1. ✅ Criar projeto GCP e ativar APIs
2. ✅ Criar Cloud SQL (PostgreSQL)
3. ✅ Criar Artifact Registry
4. ✅ Configurar segredos no Secret Manager
5. ✅ Buildar a imagem (`gcloud builds submit`)
6. ✅ Deploy no Cloud Run (`gcloud run deploy`)
7. ✅ Conectar Cloud Run ↔ Cloud SQL (`--add-cloudsql-instances`)

**Tempo estimado:** 2-3 horas
**Custo:** ~R$ 90 a R$ 150/mês (varia com uso — geralmente mais barato que Azure em times pequenos)

---

## 🔐 Variáveis de Ambiente / Secrets Necessárias (GCP)

| Nome | Onde configurar | Obrigatório |
|------|------------------|-------------|
| `AMBIENTE` | Variável de ambiente | ✅ |
| `SECRET_KEY` | Secret Manager | ✅ |
| `DATABASE_URL` | Secret Manager | ✅ |
| `ADMIN_NOME` | Variável de ambiente | ✅ |
| `ADMIN_EMAIL` | Variável de ambiente | ✅ |
| `ADMIN_SENHA_INICIAL` | Secret Manager | ✅ |

---

## 🔒 Diferenças de Segurança

### Em Produção (GCP), automaticamente:

- 🔒 **HTTPS gerenciado** — Cloud Run já serve tudo em HTTPS, com certificado grátis
- 🍪 **Cookies seguros** — Só transmitidos via HTTPS
- 🛡️ **SameSite Lax** — Proteção CSRF extra
- 🔐 **Segredos isolados** — Secret Manager, nunca em variável de ambiente pura
- 🔌 **Conexão ao banco via socket privado** — sem expor IP público do Cloud SQL
- 💾 **Backups automáticos** — Diários no Cloud SQL

---

## 📚 Documentação

- `GUIA_GCP_DEPLOY.md` — Passo-a-passo do deploy
- `Manual_USUARIO_Housi_v1.1.docx` — Como usar
- `Documentacao_TECNICA_Housi_v1.1.docx` — Detalhes técnicos

---

## 💡 Funcionalidades

(Mesmas da versão local/Azure + benefícios da cloud)

- 🔐 Login seguro com bcrypt + validação de senha forte
- 📊 Dashboard com KPIs e gráficos
- 👥 Gestão de Colaboradores (com importação Excel)
- 💻 Gestão de Ativos (Notebooks e Celulares)
- 📦 Cadastro de Estoque flexível
- 🪄 Auto-preenchimento por número de série
- 🏷️ Hostname automático (HSI-XX-XXXX)
- ➕ Opção "Outro" para Áreas/Fabricantes/Modelos
- 🔄 Histórico automático de movimentações
- 📊 Exportação para Excel

---

## 🆘 Suporte

**Danrlei Oliveira** (Admin)
- 📧 danrlei.olikveira@housi.com.br
- 🏢 Tech (TI)

---

## 📄 Versão

**v1.1 Cloud-Ready (GCP)** — Julho/2026

Sistema adaptado para Google Cloud mantendo compatibilidade local e com a versão Azure.
Mesmo código, três ambientes possíveis!
