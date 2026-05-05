import serial
import sqlite3
import threading
import time
import socket
import os
from datetime import datetime
from pathlib import Path

CONNECTION_MODE = os.getenv('CONNECTION_MODE', 'serial')

BAUD_RATE = 9600
TIMEOUT = 1
RECONNECT_DELAY = 5  # Секунды между попытками переподключения

# Настройки БД
DB_PATH = Path(os.getenv('DB_PATH', 'water_flow.db'))
DEFAULT_SERIAL_PORT = os.getenv('SERIAL_PORT', '/tmp/vserial2')

class WaterFlowLogger:
    def __init__(self, connection_mode=CONNECTION_MODE, db_path=DB_PATH, **kwargs):
        self.connection_mode = connection_mode
        self.db_path = db_path
        self.connection = None
        self.running = False
        
        if connection_mode == 'serial':
            self.serial_port = kwargs.get('serial_port', DEFAULT_SERIAL_PORT)
            self.baud_rate = kwargs.get('baud_rate', int(os.getenv('BAUD_RATE', BAUD_RATE)))
        
        # Инициализация БД
        self.init_database()
    
    def init_database(self):
        """Создаёт таблицу в БД если её нет"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS water_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                pressure REAL,
                volume REAL
            )
        ''')
        
        conn.commit()
        conn.close()
        print(f"База данных инициализирована: {self.db_path}")
    
    def connect_serial(self):
        """Подключается через Serial порт"""
        # Проверяем, существует ли порт
        if not os.path.exists(self.serial_port):
            print(f"Порт {self.serial_port} не найден")
            print(f"   Убедитесь, что socat запущен:")
            print(f"   socat -d -d PTY,raw,echo=0 OPEN:{self.serial_port}")
            return False
        
        try:
            self.connection = serial.Serial(
                port=self.serial_port,
                baudrate=self.baud_rate,
                timeout=TIMEOUT
            )
            print(f"Подключено к {self.serial_port} на скорости {self.baud_rate}")
            return True
        except serial.SerialException as e:
            print(f"Ошибка подключения к Serial: {e}")
            return False
    
    
    def connect(self):
        """Подключается в зависимости от режима"""
        if self.connection_mode == 'serial':
            return self.connect_serial()
        else:
            print(f"Неизвестный режим подключения: {self.connection_mode}")
            return False
    
    def read_line(self):
        """Читает строку из соединения"""
        try:
            if self.connection_mode == 'serial':
                if self.connection and self.connection.in_waiting:
                    return self.connection.readline().decode('utf-8').strip()
        except Exception as e:
            print(f"Ошибка чтения: {e}")
        return None
    
    def parse_serial_data(self, line):
        """Парсит строку из Serial и возвращает (pressure, volume)"""
        try:
            # Ожидаемый формат: "Pressure: X.XX | Volume: Y.YY"
            parts = line.split('|')
            if len(parts) != 2:
                return None
            
            pressure = float(parts[0].replace('Pressure:', '').strip())
            volume = float(parts[1].replace('Volume:', '').strip())
            
            return pressure, volume
        except (ValueError, IndexError) as e:
            print(f"Ошибка парса: {line} -> {e}")
            return None
    
    def save_to_database(self, pressure, volume):
        """Сохраняет данные в БД"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO water_data (timestamp, pressure, volume)
                VALUES (datetime('now'), ?, ?)
            ''', (pressure, volume))
            
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            print(f"Ошибка БД: {e}")
    
    def read_loop(self):
        """Основной цикл чтения из соединения и сохранения в БД с автопереподключением"""
        print("Начинаю чтение данных...")
        self.running = True
        consecutive_errors = 0
        
        while self.running:
            try:
                # Если соединение потеряно, пытаемся переподключиться
                if not self.connection or not self.connection.is_open:
                    print(f"Соединение потеряно. Повторное подключение через {RECONNECT_DELAY} с...")
                    time.sleep(RECONNECT_DELAY)
                    if not self.connect():
                        consecutive_errors += 1
                        if consecutive_errors > 10:
                            print("Не удалось переподключиться после 10 попыток. Работа остановлена.")
                            self.running = False
                        continue
                    consecutive_errors = 0
                
                line = self.read_line()
                
                if line:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] Получено: {line}")
                    
                    data = self.parse_serial_data(line)
                    if data:
                        pressure, volume = data
                        self.save_to_database(pressure, volume)
                        print(f"Сохранено: P={pressure:.2f} bar, V={volume:.2f} L")
                
                time.sleep(0.05)  # Меньше нагрузки на процессор
            
            except KeyboardInterrupt:
                self.running = False
            except Exception as e:
                print(f"Ошибка в цикле чтения: {e}")
                consecutive_errors += 1
                time.sleep(0.5)
    
    def start(self):
        """Запускает логгер"""
        if not self.connect():
            print("Не удалось подключиться. Выход.")
            return False
        
        # Запускаем цикл чтения в отдельном потоке
        thread = threading.Thread(target=self.read_loop, daemon=True)
        thread.start()
        
        return True
    
    def stop(self):
        """Останавливает логгер"""
        self.running = False
        if self.connection:
            try:
                self.connection.close()
            except:
                pass
        print("Логгер остановлен")

if __name__ == "__main__":
    print("=" * 50)
    print("Система мониторинга потока воды")
    print("=" * 50)
    print(f"Режим подключения: {CONNECTION_MODE}")
    print(f"Порт: {DEFAULT_SERIAL_PORT}")
    print(f"База данных: {DB_PATH}")
    print("=" * 50)
    print()
    
    logger = WaterFlowLogger()
    
    try:
        if logger.start():
            print("\nЛоггер запущен. Нажмите Ctrl+C для выхода.\n")
            while True:
                time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\nОстановка...")
        logger.stop()
        print("Логгер остановлен")
