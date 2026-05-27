# Автоматизация откликов на kwork

## Требования

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (с поддержкой WSL2 на Windows)
- [Git](https://git-scm.com/)
- [Make](https://www.gnu.org/software/make/) (опционально, но удобно)

## Быстрый старт

### 1. Клонировать репозиторий

```bash
git clone <url-репозитория>
cd <папка-проекта>
```

### 2. Запустить проект

#### Для разработки (с hot-reload)

```bash
make dev
```

или без make:

```bash
docker compose -f docker-compose.dev.yml up
```

Приложение будет доступно:

- **Фронтенд**: <http://localhost:5173>
- **Бэкенд**: <http://localhost:8000>

#### Для продакшена (тестирование сборки)

```bash
make prod
```

или:

```bash
docker compose -f docker-compose.prod.yml up -d
```

## Доступные команды

### С Makefile

| Команда | Описание |
|---------|----------|
| `make dev` | Запустить разработку (с логами в терминале) |
| `make dev-d` | Запустить разработку в фоне |
| `make build-dev` | Пересобрать и запустить разработку |
| `make down-dev` | Остановить разработку |
| `make logs-dev` | Посмотреть логи разработки |
| `make prod` | Запустить продакшен в фоне |
| `make build-prod` | Пересобрать и запустить продакшен |
| `make down-prod` | Остановить продакшен |
| `make logs-prod` | Посмотреть логи продакшена |
| `make ps` | Статус контейнеров |
| `make clean` | Очистить неиспользуемые образы |

### Без Makefile

```bash
# Разработка
docker compose -f docker-compose.dev.yml up
docker compose -f docker-compose.dev.yml up --build
docker compose -f docker-compose.dev.yml down

# Продакшен
docker compose -f docker-compose.prod.yml up -d
docker compose -f docker-compose.prod.yml up --build -d
docker compose -f docker-compose.prod.yml down
```

## Структура проекта

```
project/
├── frontend/
│   ├── Dockerfile.dev      # для разработки (Vite)
│   ├── Dockerfile.prod     # для продакшена (nginx)
│   └── src/ ...
├── backend/
│   ├── Dockerfile.dev
│   ├── Dockerfile.prod
│   └── src/ ...
├── docker-compose.dev.yml   # конфиг для разработки
├── docker-compose.prod.yml  # конфиг для продакшена
├── Makefile                 # удобные команды
└── README.md
```

### Доступ к приложению

| Режим | URL |
|-------|-----|
| Разработка (фронт) | <http://localhost:5173> |
| Разработка (бэк) | <http://localhost:8000> |
| Продакшен (фронт) | <http://localhost:5173>  |
| Продакшен (бэк) | <http://localhost:8000> |

## Полезные команды

```bash
# Посмотреть логи конкретного сервиса
docker compose -f docker-compose.dev.yml logs -f frontend

# Закрыть все контейнеры и удалить volumes
docker compose -f docker-compose.dev.yml down -v

# Пересобрать без кеша
docker compose -f docker-compose.dev.yml build --no-cache
```
