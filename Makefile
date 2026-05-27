.PHONY: dev prod build-dev build-prod down-dev down-prod logs logs-dev logs-prod

# === РАЗРАБОТКА ===
dev:
	docker compose -f docker-compose.dev.yml up

dev-d:
	docker compose -f docker-compose.dev.yml up -d

build-dev:
	docker compose -f docker-compose.dev.yml up --build

down-dev:
	docker compose -f docker-compose.dev.yml down

logs-dev:
	docker compose -f docker-compose.dev.yml logs -f

# === ПРОДАКШЕН ===
prod:
	docker compose -f docker-compose.prod.yml up -d

build-prod:
	docker compose -f docker-compose.prod.yml up --build -d

down-prod:
	docker compose -f docker-compose.prod.yml down

logs-prod:
	docker compose -f docker-compose.prod.yml logs -f

# === ПОЛЕЗНЫЕ УТИЛИТЫ ===
restart-dev: down-dev dev-d
restart-prod: down-prod prod

ps:
	docker compose -f docker-compose.dev.yml ps

clean:
	docker system prune -f

help:
	@echo "📦 Команды для работы:"
	@echo "  make dev         - Запустить разработку (с логами)"
	@echo "  make dev-d       - Запустить разработку в фоне"
	@echo "  make build-dev   - Пересобрать и запустить разработку"
	@echo "  make down-dev    - Остановить разработку"
	@echo ""
	@echo "  make prod        - Запустить продакшен в фоне"
	@echo "  make build-prod  - Пересобрать и запустить продакшен"
	@echo "  make down-prod   - Остановить продакшен"
	@echo ""
	@echo "  make logs-dev    - Смотреть логи разработки"
	@echo "  make logs-prod   - Смотреть логи продакшена"
	@echo "  make ps          - Статус контейнеров"
	@echo "  make clean       - Очистить неиспользуемые образы"