# Credit Union Management System

Полнофункциональная система управления кредитным союзом с веб-интерфейсом и API.

## Структура проекта

- `backend/` - FastAPI backend с PostgreSQL базой данных
- `frontend/` - React TypeScript frontend с современным UI

## Возможности

### Backend (FastAPI)
- Аутентификация и авторизация пользователей
- Управление членами кредитного союза
- Система займов и платежей
- Отчеты и аналитика
- Мультитенантность для организаций
- Распределения прибыли

### Frontend (React + TypeScript)
- Современный адаптивный интерфейс
- Административная панель
- Личный кабинет члена
- Управление займами и платежами
- Просмотр отчетов и транзакций

## Технологии

### Backend
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- JWT аутентификация
- Docker

### Frontend
- React 18
- TypeScript
- Vite
- Tailwind CSS
- Axios
- React Router

## Установка и запуск

### Backend
```bash
cd backend
pip install -r requirements.txt
docker-compose up -d
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Лицензия

MIT License
