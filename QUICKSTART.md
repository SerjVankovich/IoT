# Быстрый старт - локальный запуск без Docker

## Требования

- Python 3.9+
- Node.js 16+
- Arduino IDE (опционально, для загрузки кода на контроллер)

## Шаг 1: Подготовка

```bash
# Перейдите в папку проекта
cd /Users/svankovich/Documents/IoT

# Создайте виртуальное окружение Python
python3 -m venv venv

# Активируйте виртуальное окружение
source venv/bin/activate  # macOS/Linux
# или
venv\Scripts\activate  # Windows

# Установите Python зависимости
pip install -r requirements.txt
```

## Шаг 2: Запуск Backend (Flask API)

```bash
# В первом терминале
source venv/bin/activate
python app.py
```

Вы должны увидеть:
```
* Running on http://0.0.0.0:5000
```

Проверьте здоровье API:
```bash
curl http://localhost:5000/api/health
```

## Шаг 3: Запуск Serial Логгера (опционально)

```bash
# Во втором терминале
source venv/bin/activate
python serial_logger.py
```

**Важно:** Перед запуском проверьте правильный Serial порт в `serial_logger.py`:

```python
SERIAL_PORT = '/dev/ttyUSB0'  # Измените на ваш порт!
```

Найти свой порт:
```bash
# macOS/Linux
ls /dev/tty*

# Windows
# Откройте Device Manager и посмотрите COM порты
```

## Шаг 4: Запуск Frontend (React)

```bash
# В третьем терминале
cd frontend
npm install
npm start
```

Браузер должен открыться на `http://localhost:3000`

## Проверка

1. **Откройте приложение**: http://localhost:3000
2. **Проверьте API**: http://localhost:5000/api/latest
3. **Проверьте БД**: `sqlite3 water_flow.db`

## Остановка

```bash
# Нажмите Ctrl+C в каждом терминале
```

## Генерирование тестовых данных

Если у вас нет Arduino, вы можете добавить тестовые данные напрямую в БД:

```bash
sqlite3 water_flow.db << EOF
INSERT INTO water_data (timestamp, pressure, volume) VALUES 
  (datetime('now', '-100 minutes'), 1.5, 50.0),
  (datetime('now', '-90 minutes'), 1.8, 75.5),
  (datetime('now', '-80 minutes'), 2.1, 110.2),
  (datetime('now', '-70 minutes'), 1.9, 145.8),
  (datetime('now', '-60 minutes'), 2.2, 190.5),
  (datetime('now', '-50 minutes'), 2.0, 225.1),
  (datetime('now', '-40 minutes'), 2.3, 280.7),
  (datetime('now', '-30 minutes'), 2.1, 315.4),
  (datetime('now', '-20 minutes'), 1.7, 350.2),
  (datetime('now', '-10 minutes'), 2.4, 400.8),
  (datetime('now'), 2.0, 445.5);
EOF
```

Затем обновите страницу браузера.

## Проблемы

### "Port already in use"
```bash
# Найти процесс на портах
lsof -i :5000   # для API
lsof -i :3000   # для Frontend

# Завершить процесс
kill -9 <PID>
```

### "Cannot find module 'react'"
```bash
cd frontend
npm install
```

### "Serial port not found"
- Проверьте подключение Arduino
- Используйте Arduino IDE для проверки порта
- Обновите SERIAL_PORT в `serial_logger.py`

## Следующие шаги

После локального тестирования, переходите на Docker:
```bash
docker-compose up --build
```

---

Готово.
