# Система мониторинга потока воды

Полное решение для мониторинга давления и объёма воды с использованием Arduino, Python, React и Docker.

## Структура проекта

### Симуляция и схемы
- `waterPressure.sim1` - схема устройства для симулятора **SimulIDE** (используйте вместе с [SIMULIDE_SETUP.md](SIMULIDE_SETUP.md) для тестирования без реального Arduino)

```
IoT/
├── serial_logger.py          # Логгер данных с Arduino через Serial
├── app.py                    # Flask API backend
├── requirements.txt          # Python зависимости
├── Dockerfile.backend        # Docker контейнер для Python API
├── Dockerfile.frontend       # Docker контейнер для React
├── docker-compose.yml        # Оркестрация контейнеров
├── frontend/
│   ├── package.json
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── App.js
│   │   ├── index.js
│   │   ├── index.css
│   │   └── components/
│   │       ├── DashboardChart.js
│   │       └── StatsPanel.js
│   ├── nginx.conf
│   └── .env
└── data/                     # Папка для SQLite БД (создаётся автоматически)
```

## Быстрый старт

### Вариант 1: Локальный запуск (для тестирования)

#### 1. Установка Python зависимостей
```bash
pip install -r requirements.txt
```

#### 2. Запуск Flask API
```bash
python app.py
```
API будет доступен на `http://localhost:5000`

#### 3. Запуск Serial логгера (отдельный терминал)
```bash
python serial_logger.py
```

> Настройте порт Serial в `serial_logger.py`:
> - macOS: `/dev/tty.usbserial-*`
> - Linux: `/dev/ttyUSB0` или `/dev/ttyACM0`
> - Windows: `COM3`, `COM4` и т.д.

#### 4. Запуск React фронтенда
```bash
cd frontend
npm install
npm start
```
Откройте браузер: `http://localhost:3000`

### Вариант 2: Запуск с Docker Compose (рекомендуется)

```bash
# Сборка и запуск всех контейнеров
docker-compose up --build

# Или в фоновом режиме
docker-compose up -d --build
```

Доступ:
- **Фронтенд**: http://localhost:3000
- **API**: http://localhost:5000
- **База данных**: `data/water_flow.db`

Остановка:
```bash
docker-compose down
```

## API Endpoints

### Получить последние данные
```
GET /api/latest
```
**Ответ:**
```json
{
  "timestamp": "2026-04-28 14:30:45",
  "pressure": 2.45,
  "volume": 125.30
}
```

### Получить данные за период
```
GET /api/data?limit=100
GET /api/data?hours=24
```

### Получить статистику
```
GET /api/stats?hours=24
```
**Ответ:**
```json
{
  "period_hours": 24,
  "count": 86400,
  "avg_pressure": 2.15,
  "max_pressure": 3.50,
  "min_pressure": 0.50,
  "volume_change": 450.25,
  "max_volume": 500.00
}
```

### Экспортировать все данные
```
GET /api/export
```

### Проверка здоровья API
```
GET /api/health
```

## Arduino Код

Убедитесь, что Arduino код правильно настроен:

```cpp
// Датчик потока на пине 2 (ПРЕРЫВАНИЕ)
pinMode(2, INPUT);
attachInterrupt(digitalPinToInterrupt(2), countPulse, RISING);

// Датчик давления на A0
int raw = analogRead(A0);
float voltage = raw * (5.0 / 1023.0);
float pressure = voltage * 2.0;

// Serial вывод в формате:
// "Pressure: X.XX | Volume: Y.YY"
```

## React Компоненты

- **App.js**: Главный компонент, управление состоянием и API запросы
- **DashboardChart.js**: Интерактивные графики с использованием Recharts
- **StatsPanel.js**: Панель статистики за 24 часа

## Docker Компоненты

### Backend Контейнер
- Python 3.11
- Flask API
- SQLite БД
- Поддержка Serial (для локального запуска)

### Frontend Контейнер
- Node.js builder stage
- React приложение
- Nginx веб-сервер
- Прокси для API запросов

### Сеть
- Все контейнеры в сети `water-network`
- API доступен изнутри как `http://api:5000`

## База данных

SQLite таблица `water_data`:
```sql
CREATE TABLE water_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    pressure REAL,
    volume REAL
);
```

Доступ к БД:
```bash
sqlite3 data/water_flow.db
SELECT * FROM water_data LIMIT 10;
```

## Подключение Serial портов в Docker

Для запуска логгера Serial в Docker контейнере, раскомментируйте сервис `serial-reader` в `docker-compose.yml`.

**Важно для Linux:**
```yaml
devices:
  - /dev:/dev  # Предоставить доступ к USB портам
```

## Типичные проблемы

### Ошибка подключения Serial
- Проверьте правильный порт в `serial_logger.py`
- Используйте `ls /dev/tty*` (macOS/Linux) или Device Manager (Windows)

### Frontend не видит API
- Убедитесь, что API запущен на port 5000
- Проверьте CORS (включен в `app.py`)
- Проверьте URL в `frontend/.env`

### Docker контейнеры не запускаются
```bash
docker-compose logs api
docker-compose logs frontend
```

### База данных не создаётся
```bash
mkdir -p data
chmod 777 data
```

## Масштабирование

Для продакшена:
1. Используйте PostgreSQL вместо SQLite
2. Добавьте Redis для кэширования
3. Настройте SSL/HTTPS
4. Используйте reverse proxy (nginx, traefik)
5. Настройте логирование и мониторинг

## Лицензия

MIT

## Разработка

```bash
# Установка зависимостей для разработки
pip install -r requirements.txt pytest pytest-cov

# Запуск тестов
pytest

# Code style
pip install black pylint
black *.py
```

## Поддержка

Для вопросов и проблем, проверьте:
- Логи контейнеров: `docker-compose logs`
- Консоль браузера: F12 Developer Tools
- Serial монитор Arduino IDE

---

**Последнее обновление:** 2026-04-28
