# ☁️ GUIA DE DEPLOY NO GOOGLE CLOUD

> **Sistema:** Inventário de TI - Housi
> **Versão:** 1.1 Cloud-Ready (GCP)
> **Tempo estimado:** 2-3 horas
> **Custo mensal estimado:** ~R$ 90 a R$ 150 (varia com uso)

---

## 📋 ÍNDICE

```
🏗️ FASE 1: Projeto e APIs (10 min)
🗄️ FASE 2: Cloud SQL (PostgreSQL) (15 min)
📦 FASE 3: Artifact Registry (5 min)
🔐 FASE 4: Secret Manager (10 min)
🚀 FASE 5: Build e Deploy no Cloud Run (15 min)
⚙️ FASE 6: Conectar Cloud Run ao Cloud SQL (5 min)
🌐 FASE 7: Domínio + SSL (Opcional - 20 min)
✅ FASE 8: Testes e Validação (30 min)
```

**Diferença chave em relação ao Azure:** no GCP não existe "App Service". O
equivalente é o **Cloud Run**, que roda containers (por isso incluímos um
`Dockerfile` neste pacote). O banco de dados profissional equivalente ao
Azure Database for PostgreSQL é o **Cloud SQL**.

| Azure | Google Cloud |
|---|---|
| Resource Group | Projeto GCP |
| App Service | Cloud Run |
| Azure Database for PostgreSQL | Cloud SQL (PostgreSQL) |
| Application Insights | Cloud Logging / Cloud Monitoring |
| Local Git Deploy | Cloud Build (a partir do Dockerfile) |
| Environment Variables | Variáveis + Secret Manager |

---

## 🏗️ FASE 1: Criar Projeto e Ativar APIs

### 1.1 Criar o projeto

1. Acessar: **https://console.cloud.google.com**
2. Login com a conta corporativa Housi (ou pessoal, se for teste)
3. Menu superior → **"Select a project"** → **"New Project"**

| Campo | Valor |
|-------|-------|
| **Project name** | `inventario-housi` |
| **Region padrão (sugestão)** | `southamerica-east1` (São Paulo) |

### 1.2 Ativar as APIs necessárias

No Cloud Shell (ícone `>_` no topo do Console) ou no seu terminal com
[gcloud CLI](https://cloud.google.com/sdk/docs/install) instalado:

```bash
gcloud config set project inventario-housi

gcloud services enable \
  run.googleapis.com \
  sqladmin.googleapis.com \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com \
  secretmanager.googleapis.com
```

⏱️ **Tempo:** 2-3 minutos

---

## 🗄️ FASE 2: Criar o Cloud SQL (PostgreSQL)

### 2.1 Criar a instância

```bash
gcloud sql instances create db-inventario-housi \
  --database-version=POSTGRES_16 \
  --tier=db-f1-micro \
  --region=southamerica-east1 \
  --storage-size=10GB \
  --storage-type=SSD \
  --backup-start-time=03:00
```

⏱️ **Tempo:** 5-10 minutos (a instância leva um tempo pra ficar pronta)

> 💡 `db-f1-micro` é o tier mais barato, bom pra começar. Depois dá pra
> escalar sem downtime (`gcloud sql instances patch --tier=...`).

### 2.2 Criar o banco de dados

```bash
gcloud sql databases create inventario --instance=db-inventario-housi
```

### 2.3 Criar o usuário e senha

```bash
gcloud sql users create housi_admin \
  --instance=db-inventario-housi \
  --password=SUA_SENHA_FORTE_AQUI
```

⚠️ **ANOTE A SENHA!** Vai usar na FASE 4.

### 2.4 Anotar o "Connection Name"

```bash
gcloud sql instances describe db-inventario-housi --format="value(connectionName)"
```

Vai retornar algo como:

```
inventario-housi:southamerica-east1:db-inventario-housi
```

📝 **GUARDE!** Esse é o `INSTANCE_CONNECTION_NAME`, usado nas próximas fases.

---

## 📦 FASE 3: Criar o Artifact Registry (onde a imagem Docker fica guardada)

```bash
gcloud artifacts repositories create inventario-housi \
  --repository-format=docker \
  --location=southamerica-east1 \
  --description="Imagens do sistema de inventário Housi"
```

⏱️ **Tempo:** 1 minuto

---

## 🔐 FASE 4: Configurar Segredos no Secret Manager

Em vez de deixar senha e chave secreta soltas em variáveis de ambiente
simples (como no Azure), no GCP o recomendado é usar o **Secret Manager**.

### 4.1 Gerar a SECRET_KEY

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### 4.2 Montar a DATABASE_URL

Formato (conexão via socket Unix, que o Cloud Run monta automaticamente):

```
postgresql+psycopg2://housi_admin:SUA_SENHA@/inventario?host=/cloudsql/INSTANCE_CONNECTION_NAME
```

Exemplo real:

```
postgresql+psycopg2://housi_admin:SenhaForte123@/inventario?host=/cloudsql/inventario-housi:southamerica-east1:db-inventario-housi
```

### 4.3 Criar os secrets

```bash
echo -n "COLE_A_SECRET_KEY_AQUI" | gcloud secrets create secret-key --data-file=-

echo -n "COLE_A_DATABASE_URL_AQUI" | gcloud secrets create database-url --data-file=-

echo -n "Housi@123" | gcloud secrets create admin-senha-inicial --data-file=-
```

⏱️ **Tempo:** 5 minutos

---

## 🚀 FASE 5: Build da Imagem e Deploy no Cloud Run

### 5.1 Build da imagem (usando o Dockerfile deste pacote)

Na pasta do projeto (onde está o `Dockerfile`):

```bash
gcloud builds submit \
  --tag southamerica-east1-docker.pkg.dev/inventario-housi/inventario-housi/app:v1
```

⏳ **Tempo:** 5-10 minutos na primeira vez (o Cloud Build baixa e monta tudo)

### 5.2 Deploy no Cloud Run

```bash
gcloud run deploy inventario-housi \
  --image=southamerica-east1-docker.pkg.dev/inventario-housi/inventario-housi/app:v1 \
  --region=southamerica-east1 \
  --platform=managed \
  --allow-unauthenticated \
  --add-cloudsql-instances=INSTANCE_CONNECTION_NAME \
  --set-env-vars=AMBIENTE=producao,ADMIN_NOME="Danrlei Oliveira",ADMIN_EMAIL=danrlei.olikveira@housi.com.br \
  --set-secrets=SECRET_KEY=secret-key:latest,DATABASE_URL=database-url:latest,ADMIN_SENHA_INICIAL=admin-senha-inicial:latest \
  --min-instances=0 \
  --max-instances=3 \
  --memory=512Mi
```

> 💡 `--allow-unauthenticated` deixa o sistema acessível publicamente (com
> login próprio do sistema protegendo o acesso). Se quiser restringir por
> IP ou exigir autenticação do Google também, dá pra configurar depois via
> Identity-Aware Proxy (IAP).

⏱️ **Tempo:** 2-3 minutos

Ao final, o comando retorna a URL do serviço, algo como:

```
https://inventario-housi-XXXXXXXXXX-rj.a.run.app
```

✅ **Essa já é uma URL HTTPS, com SSL automático e grátis do Google.**

---

## ⚙️ FASE 6: Conferir a Conexão Cloud Run ↔ Cloud SQL

A flag `--add-cloudsql-instances` na Fase 5.2 já cuida de montar o socket
Unix (`/cloudsql/...`) dentro do container automaticamente. Não precisa de
Cloud SQL Auth Proxy manual nem de liberar IP público do banco.

### Testar a conexão

```bash
curl https://inventario-housi-XXXXXXXXXX-rj.a.run.app/health
```

Resposta esperada:

```json
{"status": "ok", "ambiente": "producao"}
```

Se aparecer erro 500, veja a seção de **Troubleshooting** mais abaixo.

---

## 🌐 FASE 7: Domínio Próprio (OPCIONAL)

Pra usar `inventario.housi.com.br` em vez da URL `*.run.app`:

### 7.1 Mapear o domínio

```bash
gcloud run domain-mappings create \
  --service=inventario-housi \
  --domain=inventario.housi.com.br \
  --region=southamerica-east1
```

### 7.2 Configurar DNS

O comando acima retorna os registros DNS necessários (geralmente um
**CNAME** apontando pro Google). Adicione no provedor DNS da Housi.

⏳ A propagação e emissão do certificado SSL grátis pode levar até 24h,
mas normalmente fica pronto em minutos.

---

## ✅ FASE 8: Testes e Validação

### 8.1 Checklist de Funcionalidades

- [ ] Tela de login carrega corretamente
- [ ] HTTPS funcionando (cadeado verde)
- [ ] Login com admin funciona
- [ ] Troca de senha forçada no primeiro login
- [ ] Validação de senha forte funcionando (5 regras)
- [ ] Dashboard carrega com gráficos
- [ ] Cadastro de colaborador funciona
- [ ] Importação de planilha Excel funciona
- [ ] Cadastro de ativo em ESTOQUE funciona
- [ ] Hostname gerado automaticamente ao vincular colaborador
- [ ] Filtros na listagem funcionam
- [ ] Exportação Excel funciona
- [ ] Histórico aparece corretamente

### 8.2 Configurar Backups do Cloud SQL

Backups automáticos diários já foram habilitados na Fase 2.1
(`--backup-start-time=03:00`). Pra conferir:

```bash
gcloud sql instances describe db-inventario-housi --format="value(settings.backupConfiguration)"
```

### 8.3 Configurar Alertas de Orçamento

1. Console → **Billing → Budgets & alerts → + Create budget**
2. **Amount:** `R$ 200`
3. **Alert thresholds:** `80%` e `100%`
4. **Email:** seu e-mail

---

## 🆘 TROUBLESHOOTING

### Ver Logs em Tempo Real

```bash
gcloud run services logs tail inventario-housi --region=southamerica-east1
```

Ou no Console: **Cloud Run → inventario-housi → Logs**

### Erro 1: "Application failed to start" / erro 500 no /health

**Causa:** Variável de ambiente ou secret faltando/errado.

**Solução:**
1. Confirme os 3 secrets (`secret-key`, `database-url`, `admin-senha-inicial`)
2. Confirme que `--set-secrets` no deploy usa os nomes certos das variáveis
   (`SECRET_KEY`, `DATABASE_URL`, `ADMIN_SENHA_INICIAL`)

### Erro 2: "could not connect to server" (banco)

**Causa:** Cloud SQL não conectado ao serviço.

**Solução:**
1. Confirme que o deploy incluiu `--add-cloudsql-instances=INSTANCE_CONNECTION_NAME`
2. Confirme que a `DATABASE_URL` usa exatamente
   `?host=/cloudsql/INSTANCE_CONNECTION_NAME` (não IP, não `localhost`)

### Erro 3: Site lento ou "cold start" demorado

**Causa:** `--min-instances=0` desliga tudo quando não há uso.

**Solução:** Se o time usa o sistema com frequência, aumente pra
`--min-instances=1` (mantém 1 instância sempre ativa, custa um pouco mais).

### Erro 4: Erro 403 Forbidden ao acessar a URL

**Causa:** Deploy sem `--allow-unauthenticated`.

**Solução:**
```bash
gcloud run services add-iam-policy-binding inventario-housi \
  --region=southamerica-east1 \
  --member="allUsers" \
  --role="roles/run.invoker"
```

---

## 🔄 ATUALIZAÇÕES FUTURAS (novo deploy)

Toda vez que o código mudar, basta rebuildar e redeployar:

```bash
gcloud builds submit \
  --tag southamerica-east1-docker.pkg.dev/inventario-housi/inventario-housi/app:v2

gcloud run deploy inventario-housi \
  --image=southamerica-east1-docker.pkg.dev/inventario-housi/inventario-housi/app:v2 \
  --region=southamerica-east1
```

> 💡 Ou automatize tudo com o `cloudbuild.yaml` incluído neste pacote,
> conectando o repositório Git ao Cloud Build pra deploy automático a cada
> push na branch `main`.

---

## 📊 MONITORAMENTO CONTÍNUO

### Cloud Monitoring

Console → **Monitoring → Dashboards → Cloud Run**

- 📈 Requisições por segundo
- ⏱️ Latência
- ❌ Taxa de erros
- 💾 Uso de memória/CPU

### Health Check

```
GET https://inventario-housi-XXXXXXXXXX-rj.a.run.app/health

Resposta:
{
  "status": "ok",
  "ambiente": "producao"
}
```

---

## 💰 CUSTOS ESPERADOS

| Recurso | Custo Mensal Estimado |
|---------|--------------------|
| Cloud Run (baixo tráfego, min-instances=0) | R$ 0 a R$ 30 |
| Cloud SQL `db-f1-micro` | ~R$ 70 a R$ 90 |
| Storage + Backup | ~R$ 10 |
| Artifact Registry | Grátis (baixo volume) |
| Cloud Build | Grátis (120 min/dia inclusos) |
| **TOTAL** | **~R$ 90 a R$ 150/mês** |

> 💡 O Cloud Run só cobra pelo tempo em que está processando requisições
> (com `min-instances=0`), então em times pequenos o custo tende a ficar
> bem mais baixo que o do Azure App Service, que cobra fixo mesmo parado.

---

## ✅ CHECKLIST FINAL

- [ ] Projeto GCP `inventario-housi` criado
- [ ] APIs ativadas (Run, SQL Admin, Artifact Registry, Cloud Build, Secret Manager)
- [ ] Cloud SQL `db-inventario-housi` criado
- [ ] Database `inventario` criado
- [ ] `INSTANCE_CONNECTION_NAME` anotado
- [ ] Artifact Registry `inventario-housi` criado
- [ ] Secrets criados (`secret-key`, `database-url`, `admin-senha-inicial`)
- [ ] Imagem Docker buildada
- [ ] Deploy no Cloud Run realizado
- [ ] `--add-cloudsql-instances` configurado
- [ ] `/health` retornando `status: ok`
- [ ] Login admin funcionando
- [ ] Colaboradores importados
- [ ] Backups automáticos confirmados
- [ ] Alertas de orçamento configurados
- [ ] (Opcional) Domínio personalizado
- [ ] (Opcional) SSL grátis ativado

---

## 📞 SUPORTE

### Google Cloud:
- **Console:** https://console.cloud.google.com
- **Docs Cloud Run:** https://cloud.google.com/run/docs
- **Docs Cloud SQL:** https://cloud.google.com/sql/docs/postgres

### Sistema:
**Danrlei Oliveira** (Admin)
- 📧 danrlei.olikveira@housi.com.br

---

**SISTEMA NA NUVEM DO GOOGLE! 🚀☁️**

*v1.1 Cloud-Ready (GCP) — Julho/2026*
