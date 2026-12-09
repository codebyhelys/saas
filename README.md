# SaaS de agendamento (multi-tenant)

Projeto de aprendizado: o código é digitado pelo Gabriel, passo a passo, com o Claude explicando cada etapa.

## Estado atual: projetos "de fábrica"

```
saas/
├── backend/            # django-admin startproject config .   (Django 6, SQLite por enquanto)
├── frontend/           # create-next-app (App Router, TypeScript, Tailwind)
├── docker-compose.yml  # Postgres, ainda não usado
└── .env.example
```

## Rodar

```powershell
cd backend
.\.venv\Scripts\python manage.py runserver     # http://localhost:8000

cd ..\frontend
npm run dev                                     # http://localhost:3000
```

Se o `.venv` não existir: `python -m venv .venv` e `.\.venv\Scripts\python -m pip install -r requirements.txt` dentro de `backend`.
