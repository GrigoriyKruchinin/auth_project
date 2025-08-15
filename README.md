# Система аутентификации и авторизации

Backend-приложение с собственной системой **аутентификации** (JWT access/refresh) и **авторизации** (**RBAC**), построенное на **FastAPI** и **PostgreSQL**. Реализованы вход/выход, обновление токена, регистрация, базовые пользовательские операции и проверка доступа к бизнес-объектам.

---

## 🧱 Стек и архитектура

**Технологии**
- FastAPI - REST API
- PostgreSQL - основная БД
- Async SQLAlchemy - асинхронный ORM
- JWT (access/refresh) - аутентификация
- bcrypt - хеширование паролей
- RBAC - авторизация по ролям и действиям
- Pydantic - схемы запросов/ответов

**Ключевые модули**
- `app/api/v1/*` - маршруты (auth, users, roles, mock, admin_panel)
- `app/services/*` - бизнес-логика (AuthService, UserService, RoleService)
- `app/db/*` - инициализация БД, сессии, миграции
- `app/core/deps.py` - зависимости (получение текущего пользователя, OAuth2 и т. д.)
- `app/schemas/*` - Pydantic-схемы
- `main.py` - точка входа приложения и lifecycle (init/close DB)

**Жизненный цикл приложения**
- При старте: подключение к БД, создание таблиц (если не созданы), загрузка seed-данных.
- При остановке: корректное закрытие соединений с БД.

---

## 🔐 Аутентификация

- Регистрация с `email`, `паролем`, ФИО.
- При логине выдаются:
  - `access_token` (по умолчанию 15–60 минут, см. `.env`)
  - `refresh_token` (по умолчанию 7 дней)
- Авторизация: заголовок `Authorization: Bearer <access_token>`
- Logout: текущий access-токен помещается в `token_blacklist`, повторное использование блокируется.

**Форматы токенов**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

## 🛡️ Авторизация (RBAC)

### Таблицы/модели

#### `roles`
| Поле | Тип | Описание |
|------|-----|----------|
| id | int | PK |
| name | str | Название роли: `admin`, `user` |
| description | str | Описание роли |

#### `business_elements`
| Поле | Тип | Описание |
|------|-----|----------|
| id | int | PK |
| name | str | Объект: `users`, `products`, `orders`, `access_rules` |
| description | str | Описание |

#### `access_roles_rules`
| Поле | Тип | Описание |
|------|-----|----------|
| role_id | int | FK → roles.id |
| element_id | int | FK → business_elements.id |
| read_permission | bool | Чтение своих |
| read_all_permission | bool | Чтение любых |
| create_permission | bool | Создание |
| update_permission | bool | Редактирование своих |
| update_all_permission | bool | Редактирование любых |
| delete_permission | bool | Удаление своих |
| delete_all_permission | bool | Удаление любых |

**Примеры**
- `admin` для `users`: `read_all=True`, `delete_all=True`, и т. д.
- `user` для `orders`: `read=True`, `update=True` - только свои.

---

## 🧪 Seed-данные при старте

При первом запуске автоматически добавляются:
- Роли: `admin`, `user`
- Пользователи с ролями
- Бизнес-объекты: `users`, `products`, `orders`, `access_rules`
- Правила доступа:
  - `admin` - полный доступ ко всем объектам
  - `user` - чтение/редактирование только своих данных


---

## 📚 API

### База
- Базовый URL локально: `http://localhost:8000`

### Аутентификация
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`

### Пользователь
- `POST /api/v1/users/register`
- `PUT /api/v1/users/me`
- `DELETE /api/v1/users/me`

### Роли (только admin)
- `POST /api/v1/roles/`
- `POST /api/v1/roles/access-rules`

### Mock-объекты
- `GET /api/v1/mock/users`
- `GET /api/v1/mock/products`
- `GET /api/v1/mock/orders`

---

## 🚀 Установка и запуск

1. **Клонировать репозиторий**
```bash
git clone https://github.com/username/repo.git
cd repo
```

2. **Создать файл окружения**
```bash
cp .env.example .env
```
При необходимости отредактируйте `.env`.

**Пример `.env`**
```
APP_ENV=dev
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=postgres
DATABASE_URL=postgresql+asyncpg://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres:5432/${POSTGRES_DB}
SECRET_KEY=supersecretkey
JWT_SECRET=supersecretjwtkey
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

3. **Запуск через Makefile**
```bash
make dockerdev
```

4. **Проверка кода**
```bash
make ruff
```

---

## ⚠️ Примечания по безопасности
- Демо-админ-панель (`/api/v1/admin-panel`) предназначена только для наглядности и **не должна использоваться в продакшне**.
- В продакшн-окружении используйте сложные значения `SECRET_KEY` и `JWT_SECRET`.
