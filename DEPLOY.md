# Guia de Deploy em Produção — AgroTrack Angola

O projeto está estruturado em **Monorepo** (`backend/` em Django Ninja + PostgreSQL e `frontend/` em Nuxt 3 PWA Offline-First).

---

## Passo 1: Publicar no GitHub
Na raiz do projeto (`c:\projeto\2026\fazenda`):
```powershell
git add .
git commit -m "feat: AgroTrack SaaS completo (Login JWT, Sync Multi-Módulo, PostgreSQL e Deploy)"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/agrotrack.git
git push -u origin main
```

---

## Passo 2: Subir o Backend + PostgreSQL (Render — 1 Clique)
O ficheiro `render.yaml` na raiz já configura automaticamente a base de dados **PostgreSQL** (`agrotrack-db`) e a API **Django** (`agrotrack-api`).

1. Aceda a [dashboard.render.com](https://dashboard.render.com) → **New +** → **Blueprint**.
2. Conecte o seu repositório GitHub `agrotrack`.
3. O Render vai detetar o `render.yaml` e criar:
   - Base de dados PostgreSQL `agrotrack-db`
   - Web Service `agrotrack-api` (com migrações automáticas e `/api/v1/healthcheck`)
4. No final, copie o URL da API, por exemplo:
   `https://agrotrack-api.onrender.com`

---

## Passo 3: Subir o Frontend PWA (Vercel)
O projeto `agrotrack-app` já está ligado em `frontend/.vercel/project.json`.

### Via Dashboard da Vercel (Recomendado para deploy automático)
1. Aceda a [vercel.com](https://vercel.com) → **Add New Project** → importe o repositório `agrotrack`.
2. Defina **Root Directory** como `frontend`.
3. Em **Environment Variables**, adicione:
   - **Name:** `NUXT_PUBLIC_API_BASE`
   - **Value:** `https://agrotrack-api.onrender.com/api/v1` *(substitua pelo seu URL do Render)*
4. Clique em **Deploy**.

### Via Terminal (Vercel CLI)
```powershell
cd c:\projeto\2026\fazenda\frontend
cmd /c "vercel login"
cmd /c "vercel --prod"
```

---

## Passo 4: Segurança Final (CORS)
Depois de ter o URL final da Vercel (ex: `https://agrotrack-app.vercel.app`), volte ao Render → `agrotrack-api` → **Environment** e atualize:
- `CORS_ORIGINS` = `https://agrotrack-app.vercel.app`
- `CSRF_TRUSTED_ORIGINS` = `https://agrotrack-app.vercel.app`

---

## Teste Rápido Online
1. Abra `https://agrotrack-api.onrender.com/api/v1/healthcheck` → deve retornar `{"status": "ok", "service": "agrotrack-api"}`.
2. Abra o seu URL da Vercel → vá a `/login` → clique em **Nova Fazenda** para criar a primeira conta.
3. Registe um animal, uma pesagem com ECC e clique em **Sync → Forçar Sincronização Global**.
