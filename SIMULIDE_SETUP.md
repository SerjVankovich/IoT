# Подключение SimulIDE к логгеру

## Настройка SimulIDE

### Шаг 1: Добавьте Serial Port в симуляцию

1. Откройте ваш проект в SimulIDE
2. Найдите компонент **Serial Port** (или создайте его через меню компонентов)
3. Добавьте его в схему
4. Настройте его свойства:
   - **Baud Rate**: 9600
   - **Port**: используйте виртуальный порт

### Шаг 2: Подключите Serial Port к Arduino

Подключите выводы TX/RX Arduino к Serial Port компоненту

### Шаг 3: Убедитесь, что ваш Arduino код выводит данные

Ваш Arduino код должен выводить в формате:
```cpp
Serial.print("Pressure: ");
Serial.print(pressure);
Serial.print(" | Volume: ");
Serial.println(totalVolume);
```

---

## Запуск логгера с SimulIDE

### Вариант 1: TCP соединение (рекомендуется)

**Преимущества:**
- Простая настройка
- Работает на всех ОС
- Не требует виртуальных COM портов

#### В SimulIDE:

1. Добавьте компонент **TCP Server** или используйте встроенную поддержку
2. Установите порт: `12345`

#### В Python:

```bash
cd /Users/svankovich/Documents/IoT
python serial_logger.py
```

Скрипт автоматически подключится на `localhost:12345`

---

### Вариант 2: Виртуальный Serial порт

#### macOS/Linux:

```bash
# Создайте виртуальную пару портов
socat -d -d PTY,raw,echo=0,waitslave PTY,raw,echo=0

# Вы получите вывод:
# /dev/ttys000 (это ваш порт для SimulIDE)
# /dev/ttys001 (это ваш порт для Python)
```

Затем обновите `serial_logger.py`:

```python
CONNECTION_MODE = 'serial'
SERIAL_PORT = '/dev/ttys001'
```

#### Windows:

Используйте программу **com0com** для создания виртуальных COM портов

---

## Быстрая проверка

1. **Запустите SimulIDE** с вашим проектом
2. **Запустите логгер**:
   ```bash
   python serial_logger.py
   ```
3. **Включите симуляцию** в SimulIDE
4. Вы должны увидеть в консоли:
   ```
   База данных инициализирована: water_flow.db
   Подключено к localhost:12345 (TCP)
   Начинаю чтение данных...
   [14:30:45] Получено: Pressure: 2.45 | Volume: 125.30
   Сохранено: P=2.45 bar, V=125.30 L
   ```

---

## Возможные проблемы

### "Connection refused"
- SimulIDE не запущен
- Неправильный TCP порт
- Убедитесь, что SimulIDE запущен и симуляция активна

### "Port already in use"
- Найдите процесс: `lsof -i :12345`
- Завершите его: `kill -9 <PID>`

### Данные не читаются
- Проверьте, что Arduino код выводит в правильном формате
- Используйте серийный монитор в SimulIDE для проверки вывода
- Убедитесь, что скорость передачи 9600 baud

---

## Переключение между режимами

Измените первые строки `serial_logger.py`:

```python
# Для реального Arduino:
CONNECTION_MODE = 'serial'
SERIAL_PORT = '/dev/ttyUSB0'

# Для SimulIDE с TCP:
CONNECTION_MODE = 'tcp'
TCP_HOST = 'localhost'
TCP_PORT = 12345
```

---

Готово.
