# Post Service (DRF + oAuth)
Современный сервис для управления постами и возможностью авторизации через Google.

## Основные возможности:
- Управление постами: Полный CRUD с возможностью ставить лайки и комментарии.
- oAuth: Авторизация через Google с последующей выдачей собственного токена для пользования ресурсом.
- API Документация: Полная интерактивная документация Swagger. 

## Технологический стек:
- Backend: Python 3.13, Django 6.x, Django REST Framework, google-auth
- Database: PostgreSQL 15, Redis
- Tools: drf-spectacular (Swagger)
- DevOps: Docker & Docker compose

---
## Быстрый запуск (Docker)

1. Клонирование репозитория:
```shell
git clone https://github.com/vladikhub/oAuth-test.git
cd oAuth-test
```

2. Настройка окружения:
```env
# Основные настройки Django
SECRET_KEY=your_django_secret_key

# Настройки подключения Google
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret

# Настройка urls для авторизации и переадресации
GOOGLE_REDIRECT_URI=http://localhost:8000/api/auth/google/callback/
GOOGLE_AUTH_URL=https://accounts.google.com/o/oauth2/v2/auth
GOOGLE_TOKEN_URL=https://oauth2.googleapis.com/token

# Настройка ключа и времени хранения state в кеше
OAUTH_STATE_CACHE_KEY_PREFIX=oauth:google:state:
OAUTH_STATE_TTL_SECONDS=300

# Настройки PostgreSQL (для Docker-контейнера db)
POSTGRES_DB=backend
POSTGRES_USER=backend
POSTGRES_PASSWORD=backend
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Настройки Redis (для Docker-контейнера redis)
BACKEND_CACHE=redis://redis:6379/1
```

3. Запуск проекта:
```shell
docker-compose up --build
```

Приложение будет доступно по адресу: `http://localhost:8000`

---
# Документация API

После запуска проекта документация в следующих форматах:
- Swagger UI: http://localhost:8000/api/docs

---

# Авторизация через Google
1. Отправить запрос на api/auth/google/login/
2. Перейти на url в ответе
3. Подтвердить права и скопировать токен возвращаемый при переадресации
4. В свагере указать токен доступа через 'Token {your token}'


---
# Административный интерфейс

Для управления настройками рассылки и модерации
1. Создайте суперпользователя (в другой командной строке в том же пути проекта, после запуска проекта): 
```shell
docker-compose exec backend python manage.py createsuperuser
``` 
2. Перейдите по пути http://localhost:8000/admin и авторизуйтесь

---

