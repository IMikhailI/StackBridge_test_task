# StackBridge Auth API

<p align="center">
  Демонстрационный REST API для аутентификации, сессий и ролевого управления доступом.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-Django-092E20?logo=django&logoColor=white">
  <img alt="DRF" src="https://img.shields.io/badge/API-Django%20REST%20Framework-A30000">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/Database-PostgreSQL-4169E1?logo=postgresql&logoColor=white">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white">
</p>

API использует роли и правила доступа к бизнес-ресурсам. JWT-сессии сохраняются на сервере, поэтому выход отзывает текущую сессию и ранее выданный токен перестаёт приниматься приложением.

## Возможности

- регистрация и вход;
- роли пользователя и правила доступа к ресурсам;
- чтение, создание и изменение демонстрационных документов с проверкой владельца;
- выдача и отзыв JWT-сессий;
- административная настройка ролей, ресурсов и правил.

## Быстрый запуск

Нужны Docker и Docker Compose. Запустите backend и PostgreSQL из корня репозитория:

~~~bash
docker compose up --build
~~~

По умолчанию API слушает **http://localhost:8001**. Внешний порт можно изменить переменной **API_PORT**.

~~~bash
API_PORT=8080 docker compose up --build
~~~

## Структура

- **accounts/** — пользователи и сессии.
- **access_control/** — роли, ресурсы и правила доступа.
- **business_api/** — защищённые демонстрационные действия.
- **config/** — настройки Django.
- **compose.yaml** и **Dockerfile** — контейнерный запуск.

Подробные маршруты, схема данных и примеры запросов описаны в исходниках приложения.

## Демонстрационные данные

При локальном старте создаются демонстрационные пользователи. Используйте опубликованные в исходном README значения только в локальном окружении; никогда не используйте их в рабочей системе или публично доступной среде.