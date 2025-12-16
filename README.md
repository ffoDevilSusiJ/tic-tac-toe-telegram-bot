# TIC-TAC-TOE Telegram Bot

Telegram бот для отправки уведомлений о результатах игры в крестики-нолики.

Интеграция проекта tic-tac-toe с Telegram для отправки уведомлений игрокам:
- При победе отправляется промокод с QR-кодом
- Регистрация игроков через Telegram

## Быстрый запуск

```bash
# 1. Клонируем репозиторий

git clone https://github.com/ffoDevilSusiJ/tic-tac-toe-telegram-bot.git
cd tic-tac-toe-telegram-bot

# 2. Настраиваем переменные окружения

cp .env.example .env
# Откройте .env и укажите TELEGRAM_BOT_TOKEN

# 3. Создаем сеть (если еще не создана)
docker network create tictactoe-network

# 4. Запускаем
docker compose up -d
```

API будет доступно на localhost:8000

## 📁 Структура проекта

```
src/
├── api_server.py      # FastAPI сервер для приема уведомлений от backend
└── polling_worker.py  # Telegram бот для регистрации пользователей

testing/
├── test_curl.bat      # Тестовый скрипт для отправки текстового уведомления
└── test_qr.bat        # Тестовый скрипт для отправки QR-кода
```

## 🔧 Как это работает

### 1. Регистрация пользователя

1. Игрок открывает Telegram бота
2. Отправляет команду `/start`
3. Вводит свой игровой никнейм (тот же, что используется на сайте)
4. Бот сохраняет связку `никнейм ↔ chat_id` в Redis

### 2. Отправка уведомлений

**Backend** отправляет POST запрос на `/api/send_message/`:

```json
{
  "username": "PlayerName",
  "text": "Победа! Промокод выдан: ABC12",
  "qr_message": "ABC12"  // опционально
}
```

**API Server** ищет `chat_id` по никнейму в Redis и отправляет сообщение:
- Если указан `qr_message` - отправляет фото с QR-кодом
- Иначе - отправляет текстовое сообщение

## 🌐 API Endpoints

### POST `/api/send_message/`

Отправляет уведомление пользователю в Telegram.

**Request Body:**
```json
{
  "username": "string",     // Игровой никнейм
  "text": "string",         // Текст сообщения
  "qr_message": "string"    // Опционально: данные для QR-кода
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Message sent"
}
```

## 🔗 Интеграция с другими сервисами

- **Backend**: [Tic-Tac-Toe Backend](https://github.com/ffoDevilSusiJ/tic-tac-toe-backend.git) - отправляет результаты игры
- **Frontend**: [Tic-Tac-Toe Frontend](https://github.com/ffoDevilSusiJ/tic-tac-toe-web.git) - игровой интерфейс
- **Redis**: Общая база данных для хранения связок пользователей

## 📋 Переменные окружения

```env
TELEGRAM_BOT_TOKEN=your_bot_token_here  # Токен от @BotFather
REDIS_HOST=redis                         # Хост Redis (по умолчанию: redis)
```

## 🧪 Тестирование

После запуска используйте тестовые скрипты:

```bash
# Windows
cd testing
test_curl.bat    # Отправить текстовое сообщение
test_qr.bat      # Отправить сообщение с QR-кодом
```