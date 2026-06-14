# POC 3D Reconstruction

Reconstrução 3D de ambientes internos a partir de vídeo. O usuário faz upload de um vídeo de tour por uma casa e o sistema gera um modelo GLB navegável no browser.

```
Vídeo → ffmpeg (frames) → COLMAP (SfM) → Nerfstudio (NeRF) → GLB → Three.js viewer
```

Em modo local, todas as etapas pesadas são substituídas por **stubs** — o pipeline completo roda em menos de 1 segundo, sem GPU, sem COLMAP, sem Nerfstudio.

---

## Pré-requisitos

| Dependência | Versão mínima | Observação |
|---|---|---|
| Python | 3.12+ | Testado com 3.14 |
| Node.js | 18+ | Testado com 20 |
| Redis | 7+ | Necessário para Celery e WebSocket |

**Redis no Windows** — a forma mais simples é via WSL ou Docker apenas para o Redis:

```bash
docker run -d -p 6379:6379 redis:7-alpine
```

---

## Estrutura do projeto

```
poc-3d/
├── apps/
│   ├── api/          ← FastAPI + Celery (Python)
│   └── web/          ← Next.js 14 (TypeScript)
├── artifacts/        ← GLBs e artefatos gerados (criado automaticamente)
├── uploads/          ← Vídeos enviados (criado automaticamente)
└── data/             ← Banco SQLite (criado automaticamente)
```

---

## Setup local (sem Docker)

### 1. Clonar e entrar no projeto

```bash
cd C:\Workspace\poc-3d
```

### 2. Configurar o ambiente da API

```bash
cd apps/api

# Criar e ativar virtualenv
python -m venv .venv
.venv\Scripts\activate        # Windows CMD/PowerShell
# ou
source .venv/Scripts/activate # Git Bash

# Instalar dependências
pip install -r requirements-dev.txt
```

### 3. Criar o arquivo `.env`

Crie `apps/api/.env` com o conteúdo abaixo (ajuste os caminhos se necessário):

```env
DATABASE_URL=sqlite+aiosqlite:///C:/Workspace/poc-3d/data/poc3d.db
REDIS_URL=redis://localhost:6379/0
UPLOAD_DIR=C:/Workspace/poc-3d/uploads
ARTIFACTS_DIR=C:/Workspace/poc-3d/artifacts
SECRET_KEY=dev-secret-key
ALLOWED_ORIGINS=["http://localhost:3000","http://localhost:3001"]

# Stubs habilitados — pipeline roda localmente sem GPU
USE_REAL_FFMPEG=false
USE_REAL_COLMAP=false
USE_REAL_NERF=false
```

> **Atenção:** `ALLOWED_ORIGINS` deve ser um array JSON com colchetes. O valor `http://localhost:3000` sem colchetes causa erro no pydantic-settings.

### 4. Instalar dependências do frontend

```bash
cd C:\Workspace\poc-3d\apps\web
npm install
```

---

## Inicialização (4 terminais)

Abra 4 terminais separados, todos a partir de `apps/api` (exceto o frontend).

### Terminal 1 — Redis

```bash
docker run -d -p 6379:6379 --name poc3d-redis redis:7-alpine
```

### Terminal 2 — API FastAPI

```bash
cd C:\Workspace\poc-3d\apps\api
source .venv/Scripts/activate   # ou .venv\Scripts\activate no CMD
uvicorn app.main:app --reload --port 8000
```

Acesse: http://localhost:8000/docs

### Terminal 3 — Worker Celery

```bash
cd C:\Workspace\poc-3d\apps\api
source .venv/Scripts/activate
celery -A app.tasks.celery_app.celery_app worker --loglevel=info --concurrency=1
```

> No Windows o worker usa `pool=solo` automaticamente (configurado em `celery_app.py`). Não é necessário passar `--pool=solo` manualmente.

### Terminal 4 — Frontend Next.js

```bash
cd C:\Workspace\poc-3d\apps\web
npm run dev
```

Acesse: http://localhost:3000

---

## Usando a POC

1. Abra http://localhost:3000
2. Arraste um vídeo MP4 (ou clique para selecionar)
3. Acompanhe o progresso em tempo real no log
4. Ao finalizar, o viewer 3D abre automaticamente com o modelo GLB

Em modo stub o pipeline completo leva menos de 1 segundo. O modelo exibido é um cubo 3D de referência — o resultado real aparece ao ativar as ferramentas GPU (ver abaixo).

---

## Onde ficam os arquivos gerados

```
poc-3d/
├── uploads/
│   └── {uuid}_nome-do-video.mp4
├── artifacts/
│   └── {job-id}/
│       ├── model.glb          ← modelo 3D final
│       ├── frames/            ← frames extraídos do vídeo
│       ├── colmap/            ← workspace COLMAP (SfM)
│       └── nerf/              ← output do Nerfstudio
└── data/
    └── poc3d.db               ← banco SQLite
```

---

## Ativar pipeline real (GPU)

Edite `apps/api/.env` e setar as flags para `true`:

```env
USE_REAL_FFMPEG=true    # requer ffmpeg instalado no PATH
USE_REAL_COLMAP=true    # requer colmap instalado no PATH
USE_REAL_NERF=true      # requer nerfstudio instalado (ns-train, ns-export)
```

O código do pipeline não muda — apenas as flags controlam se roda stub ou ferramenta real.

### Instalar ferramentas reais (opcional)

```bash
# ffmpeg
winget install ffmpeg

# COLMAP — baixar installer em https://colmap.github.io/install.html

# Nerfstudio (requer CUDA)
pip install nerfstudio
```

---

## Rodar testes

```bash
cd C:\Workspace\poc-3d\apps\api
source .venv/Scripts/activate
pytest tests/ -v
```

```bash
cd C:\Workspace\poc-3d\apps\web
npm test
```

---

## Solução de problemas

### `ALLOWED_ORIGINS` — JSONDecodeError

O campo espera um array JSON. Use colchetes:
```env
# Errado
ALLOWED_ORIGINS=http://localhost:3000

# Correto
ALLOWED_ORIGINS=["http://localhost:3000"]
```

### Worker Celery — `ValueError: not enough values to unpack`

Erro do pool `prefork` no Windows. O `celery_app.py` já configura `pool=solo` automaticamente em `sys.platform == "win32"`. Se persistir, passe explicitamente:
```bash
celery -A app.tasks.celery_app.celery_app worker --loglevel=info --concurrency=1 --pool=solo
```

### SQLAlchemy — `TypeError: descriptor '__getitem__' requires a 'typing.Union' object`

Incompatibilidade com Python 3.14. Atualize o SQLAlchemy:
```bash
pip install --upgrade sqlalchemy
```

### GLB não carrega no viewer (404)

O frontend proxia `/artifacts/*` para o FastAPI via rewrite no `next.config.mjs`. Se o viewer retornar 404:
- Confirme que a API está rodando na porta 8000
- Reinicie o `npm run dev` após qualquer alteração no `next.config.mjs`
- Confirme que `ARTIFACTS_DIR` no `.env` aponta para o mesmo diretório que o FastAPI serve

### `next.config.ts` não suportado

O Next.js 14 não aceita configuração em TypeScript. O arquivo correto é `next.config.mjs`:
```bash
# Se aparecer esse erro, verifique se next.config.ts foi removido
ls apps/web/next.config.*
# Deve mostrar apenas: next.config.mjs
```

---

## Deploy com GPU (RunPod / Vast.ai / AWS)

Não é necessário alterar nenhum código. Apenas sete as variáveis de ambiente na instância:

```env
USE_REAL_FFMPEG=true
USE_REAL_COLMAP=true
USE_REAL_NERF=true
CUDA_VISIBLE_DEVICES=0
DATABASE_URL=sqlite+aiosqlite:///./data/poc3d.db
REDIS_URL=redis://localhost:6379/0
ARTIFACTS_DIR=/app/artifacts
UPLOAD_DIR=/app/uploads
ALLOWED_ORIGINS=["https://seu-dominio.com"]
```

```bash
docker compose up --build
```
