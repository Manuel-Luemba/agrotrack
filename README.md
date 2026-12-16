# 🐄 AgroTrack Angola — Gestão de Fazendas (SaaS Offline-First)

Plataforma SaaS multi-tenant para gestão de fazendas em Angola: animais, pesagens, reprodução, saúde animal, culturas, stock, compras, vendas, finanças, funcionários e relatórios. O front-end é uma **PWA offline-first** que sincroniza os dados quando há internet.

## Tecnologias
- **Back-end:** Django + Django Ninja · JWT · PostgreSQL · multi-tenant
- **Front-end:** Nuxt 3 (PWA, offline-first) · Tailwind CSS
- **Deploy:** Render (API + PostgreSQL) · Vercel (PWA)

## Estrutura
```
backend/   API Django Ninja (apps: animals, weighing, reproduction, health, crops,
           inventory, purchases, sales, finances, employees, reports, tenants)
frontend/  PWA Nuxt 3
```

## Como correr localmente
```bash
# Back-end
cd backend
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py runserver

# Front-end
cd frontend
npm install
npm run dev
```

Guia de produção: ver [DEPLOY.md](DEPLOY.md).
