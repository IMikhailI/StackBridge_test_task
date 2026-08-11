# StackBridge Auth API

## Быстрый запуск

### Docker + PostgreSQL

```bash
docker compose up --build
```

API будет доступно по адресу `http://localhost:8001`. При старте автоматически выполняются миграции и создаются демонстрационные данные.

Внешний порт настраивается переменной `API_PORT`. Если `8001` тоже занят:

```bash
API_PORT=8080 docker compose up --build
```

Внутри контейнера приложение слушает порт `8000`.

## Демонстрационные пользователи

| Email | Пароль | Роль |
|---|---|---|
| `admin@example.com` | `Admin123!` | admin |
| `manager@example.com` | `Manager123!` | manager |
| `user@example.com` | `User123!` | user |

Эти пароли предназначены исключительно для локальной демонстрации.

## Схема управления доступом

```text
User 1 ─── * UserRole * ─── 1 Role
                                  │
                                  *
                              AccessRule
                                  *
                                  │
                                  1
                         BusinessResource

User 1 ─── * AuthSession
```

- `User` — учётная запись. Мягкое удаление выставляет `is_active=False`.
- `AuthSession` — серверная запись JWT-сессии: `id` попадает в claim `jti`, срок — в `exp`. Logout выставляет `revoked_at`, поэтому ранее выданный JWT сразу перестаёт работать.
- `Role` — именованная роль (`admin`, `manager`, `user`). У пользователя может быть несколько ролей.
- `BusinessResource` — защищаемый раздел приложения, например `documents`.
- `AccessRule` — разрешения конкретной роли для конкретного ресурса.

Разрешения одной роли:

| Поле | Значение |
|---|---|
| `can_read` | чтение своих объектов |
| `can_read_all` | чтение всех объектов |
| `can_create` | создание объектов |
| `can_update` | изменение своих объектов |
| `can_update_all` | изменение всех объектов |
| `can_delete` | удаление своих объектов |
| `can_delete_all` | удаление всех объектов |

Если ролей несколько, их разрешения объединяются логическим OR. Для действия над «своим» объектом `owner_id` должен совпасть с `request.user.id`. Неопознанный пользователь получает `401`, опознанный без нужного разрешения — `403`.

## Аутентификация

### Регистрация

```http
POST /api/auth/register/
Content-Type: application/json

{
  "email": "new@example.com",
  "password": "StrongPass1!",
  "password_repeat": "StrongPass1!",
  "first_name": "Ivan",
  "last_name": "Ivanov",
  "middle_name": "Ivanovich"
}
```

Новый пользователь автоматически получает роль `user`.

### Login

```bash
curl -X POST http://localhost:8001/api/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"email":"admin@example.com","password":"Admin123!"}'
```

Ответ содержит `access_token`. В защищённых запросах он передаётся так:

```http
Authorization: Bearer <access_token>
```

### Профиль и logout

| Метод | URL | Назначение |
|---|---|---|
| `GET` | `/api/auth/me/` | получить профиль |
| `PATCH` | `/api/auth/me/` | изменить имя, фамилию, отчество |
| `DELETE` | `/api/auth/me/` | мягко удалить аккаунт и отозвать все сессии |
| `POST` | `/api/auth/logout/` | отозвать текущую сессию |

## API правил доступа

Доступно только пользователю с ролью `admin` (либо суперпользователю). Все ViewSet поддерживают `GET`, `POST`, `PUT`, `PATCH`, `DELETE`:

| URL | Сущность |
|---|---|
| `/api/access/roles/` | роли |
| `/api/access/resources/` | защищаемые ресурсы |
| `/api/access/rules/` | правила роли для ресурса |
| `/api/access/user-roles/` | назначение ролей пользователям |

Пример изменения правила:

```bash
curl -X PATCH http://localhost:8001/api/access/rules/1/ \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"can_delete_all":true}'
```

## Mock business API

Бизнес-таблица намеренно отсутствует согласно ТЗ. Документы формируются во view, но каждый имеет `owner_id`, и над ним выполняются реальные проверки правил из БД.

| Метод | URL | Проверяемое право |
|---|---|---|
| `GET` | `/api/business/documents/` | `read` / `read_all` |
| `POST` | `/api/business/documents/` | `create` |
| `GET` | `/api/business/documents/{id}/` | `read` / `read_all` |
| `PATCH` | `/api/business/documents/{id}/` | `update` / `update_all` |
| `DELETE` | `/api/business/documents/{id}/` | `delete` / `delete_all` |

## Настройки окружения

| Переменная | По умолчанию | Назначение |
|---|---|---|
| `DJANGO_SECRET_KEY` | небезопасный dev-ключ | подпись JWT и секрет Django |
| `DJANGO_DEBUG` | `1` | режим отладки |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | разрешённые хосты |
| `JWT_ACCESS_MINUTES` | `60` | срок JWT в минутах |
| `API_PORT` | `8001` | внешний порт API при запуске через Docker Compose |
| `POSTGRES_DB` | `stackbridge` | имя базы PostgreSQL |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` | см. `compose.yaml` | подключение к PostgreSQL |

Для production необходимо задать случайный длинный `DJANGO_SECRET_KEY`, отключить debug, ограничить allowed hosts и заменить демонстрационные пароли.
