# BotFarm Service
<p align="center">
  <h2 align="center">Микросервис для управления фермой ботов</h2>
  <p align="center">
    <b>REST API • Асинхронность • Блокировки</b><br>
    <b>JWT-авторизация • PostgreSQL • Docker • Kubernetes</b>
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/Python-3.12-blue" />
    <img src="https://img.shields.io/badge/FastAPI-0.121-green" />
    <img src="https://img.shields.io/badge/PostgreSQL-16-blue" />
    <img src="https://img.shields.io/badge/Docker-%F0%9F%90%B3-blue" />
    <img src="https://img.shields.io/badge/Kubernetes-%23326ce5-blue" />
    <img src="https://img.shields.io/badge/JWT-%F0%9F%94%92-brightgreen" />
  </p>
</p>

---

## Возможности
| Функция | Описание |
| --------------------------------- | ----------------------------------------- |
| **REST API** | Управление аккаунтами ботов и администраторами (порт 8000) |
| **JWT Auth** | Безопасная аутентификация администраторов (OAuth2) |
| **Асинхронность** | Полностью асинхронный стек (FastAPI + AsyncPG + SQLAlchemy) |
| **Управление ботами** | CRUD операции для аккаунтов ботов (login, password, project, env) |
| **База данных** | PostgreSQL для хранения данных |
| **Развёртывание** | Docker + docker-compose / Kubernetes (Minikube) |
| **Миграции** | Автоматическое управление схемой БД через Alembic |
| **Миграции** | Автоматическое управление схемой БД через Alembic |

---

## Стек
```yaml
Language: Python 3.12
Database: PostgreSQL + SQLAlchemy (Async)
Auth: JWT (Python-Jose + Passlib)
Deploy: Docker + docker-compose / Kubernetes
Testing: Pytest + AsyncIO
Migrations: AlembicsyncIO
Migrations: Alembic
```
---

## Быстрый старт
```bash
git clone <repository_url>
cd VK_botferm
# Создайте .env файл на основе примера ниже
```
---

## Настройка ENV
Создайте файл `.env` в корне проекта:
```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/botfarm
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=botfarm

JWT_SECRET=super-secret-jwt-key-change-in-prod
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```
---

## Запуск через Docker
Проект полностью контейнеризирован. Запуск одной командой:

```bash
docker-compose up --build
```

Сервисы будут доступны по адресам:
* **API**: `http://localhost:8000` (Docs: `/docs`)
* **PostgreSQL**: `localhost:5432`

Логи можно смотреть командой:
```bash
docker-compose logs -f botfarm
```

---

## Запуск в Kubernetes (Minikube)

1. **Запустите Minikube**:
   ```bash
   minikube start
   ```

2. **Соберите образ в окружении Minikube**:
   ```bash
   eval $(minikube docker-env)
   docker build -t vk-botferm:latest .
   ```

3. **Примените манифесты**:
   ```bash
   kubectl apply -f postgres-deployment.yaml
   kubectl apply -f app-deployment.yaml
   ```

4. **Проверьте статус подов**:
   ```bash
   kubectl get pods
   ```

5. **Получите URL для доступа к API**:
   ```bash
   minikube service vk-botferm --url
   ```

---

## Тестирование
Для запуска тестов:

1. Убедитесь, что у вас установлен Python 3.12 и зависимости.
2. Запустите тесты:
   ```bash
   pytest tests/
   ```

---

## Структура проекта

### **📁 app/api/**
Маршруты REST API.
* **auth.py** — эндпоинты регистрации и логина администраторов.
* **user.py** — CRUD-операции с бот-аккаунтами и управление блокировками.

### **📁 app/core/**
Ядро приложения.
* **config.py** — конфигурация приложения.
* **security.py** — утилиты для хеширования паролей и работы с JWT.
* **auth.py** — зависимости для получения текущего администратора.

### **📁 app/crud/**
Слой доступа к данным (DAO).
* **admin.py** — операции с таблицей администраторов.
* **user.py** — операции с таблицей ботов.

### **📁 app/db/**
Настройки базы данных.
* **session.py** — настройка асинхронного движка SQLAlchemy.
* **init_db.py** — скрипт инициализации БД.

### **📁 app/models/**
SQLAlchemy модели (таблицы).
* **admin.py** — модель администратора (`AdminUser`).
* **user.py** — модель бота (`User`).

### **📁 app/schemas/**
Pydantic схемы (валидация данных).
* **auth.py** — схемы для токенов и создания админа.
* **user.py** — схемы для создания и отображения ботов.

### **📁 app/services/**
Бизнес-логика.
* **user_service.py** — сервис для управления блокировками пользователей (`UserLockService`).

### **📁 tests/**
Тесты на Pytest.
* **conftest.py** — фикстуры.
* **test_auth.py** — тесты авторизации.
* **test_users.py** — тесты управления пользователями.
* **test_locking.py** — тесты механизма блокировок.

### **Корневые файлы**
* **docker-compose.yml** — описание сервисов (App, DB).
* **Dockerfile** — сборка образа приложения.
* **alembic.ini** — конфиг миграций.
* **app-deployment.yaml** — манифест деплоя приложения в K8s.
* **postgres-deployment.yaml** — манифест деплоя БД в K8s.

