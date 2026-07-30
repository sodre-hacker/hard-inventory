# ⚠️ Antes de usar este pacote

Este pacote contém **apenas os arquivos que precisaram mudar** para rodar no
Google Cloud (`Dockerfile`, `cloudbuild.yaml`, `.env.example`,
`GUIA_GCP_DEPLOY.md`, `README.md`) mais os arquivos-base do backend
(`app.py`, `config.py`, `extensions.py`, `models.py`, `seed.py`,
`requirements.txt`) — que **não precisaram de nenhuma alteração** em relação
à versão Azure, já que o `config.py` já era genérico via `DATABASE_URL`.

**Faltam neste pacote** (porque não foram enviados no upload original):

```
routes/       ← Controllers/rotas
templates/    ← Views HTML
static/       ← CSS, JS, imagens
utils/        ← Utilitários
```

## O que fazer

Copie essas 4 pastas da sua versão Azure (`02-VERSAO-AZURE/`) para dentro
desta pasta (`03-VERSAO-GCP/`), sem nenhuma alteração — elas não dependem
de Azure nem de GCP, são código puro Flask/HTML/JS.

Estrutura final esperada:

```
03-VERSAO-GCP/
├── Dockerfile
├── .dockerignore
├── .env.example
├── .gitignore
├── cloudbuild.yaml
├── GUIA_GCP_DEPLOY.md
├── README.md
├── app.py
├── config.py
├── extensions.py
├── models.py
├── seed.py
├── requirements.txt
├── routes/          ← copiar da versão Azure
├── templates/        ← copiar da versão Azure
├── static/            ← copiar da versão Azure
└── utils/              ← copiar da versão Azure
```

Depois disso, é só seguir o `GUIA_GCP_DEPLOY.md` do zero.
