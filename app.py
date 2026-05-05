from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
import os

app = Flask(__name__)
CORS(app)

# Путь к БД
DB_PATH = os.getenv('DB_PATH', 'water_flow.db')

def get_db_connection():
    """Подключается к БД"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/api/health', methods=['GET'])
def health():
    """Проверка здоровья API"""
    return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()})

@app.route('/api/latest', methods=['GET'])
def get_latest():
    """Получить последние данные"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT timestamp, pressure, volume FROM water_data 
            ORDER BY id DESC LIMIT 1
        ''')
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return jsonify({
                'timestamp': row['timestamp'],
                'pressure': row['pressure'],
                'volume': row['volume']
            })
        else:
            return jsonify({'error': 'No data'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/data', methods=['GET'])
def get_data():
    """Получить данные за период
    Параметры:
    - limit: количество последних записей (по умолчанию 100)
    - hours: данные за последние N часов (если указано, limit игнорируется)
    """
    try:
        limit = request.args.get('limit', 100, type=int)
        hours = request.args.get('hours', None, type=int)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if hours:
            # Данные за последние N часов
            cursor.execute('''
                SELECT id, timestamp, pressure, volume FROM water_data
                WHERE timestamp > datetime('now', ? || ' hours')
                ORDER BY id ASC
            ''', (f'-{hours}',))
        else:
            # Последние N записей
            cursor.execute('''
                SELECT id, timestamp, pressure, volume FROM water_data
                ORDER BY id DESC LIMIT ?
            ''', (limit,))
            
        rows = cursor.fetchall()
        conn.close()
        
        data = [{
            'id': row['id'],
            'timestamp': row['timestamp'],
            'pressure': row['pressure'],
            'volume': row['volume']
        } for row in reversed(rows)]
        
        return jsonify(data)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Получить статистику"""
    try:
        hours = request.args.get('hours', 24, type=int)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                COUNT(*) as count,
                AVG(pressure) as avg_pressure,
                MAX(pressure) as max_pressure,
                MIN(pressure) as min_pressure,
                MAX(volume) - MIN(volume) as volume_change,
                MAX(volume) as max_volume
            FROM water_data
            WHERE timestamp > datetime('now', ? || ' hours')
        ''', (f'-{hours}',))
        
        row = cursor.fetchone()
        conn.close()
        
        return jsonify({
            'period_hours': hours,
            'count': row['count'],
            'avg_pressure': round(row['avg_pressure'], 2) if row['avg_pressure'] else 0,
            'max_pressure': round(row['max_pressure'], 2) if row['max_pressure'] else 0,
            'min_pressure': round(row['min_pressure'], 2) if row['min_pressure'] else 0,
            'volume_change': round(row['volume_change'], 2) if row['volume_change'] else 0,
            'max_volume': round(row['max_volume'], 2) if row['max_volume'] else 0
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export', methods=['GET'])
def export_data():
    """Экспортировать все данные в JSON"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, timestamp, pressure, volume FROM water_data ORDER BY id ASC')
        rows = cursor.fetchall()
        conn.close()
        
        data = [{
            'id': row['id'],
            'timestamp': row['timestamp'],
            'pressure': row['pressure'],
            'volume': row['volume']
        } for row in rows]
        
        return jsonify(data)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/clear', methods=['POST'])
def clear_data():
    """Очистить все данные (для тестирования)"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM water_data')
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'Data cleared'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Убедимся, что БД существует
    if not os.path.exists(DB_PATH):
        print(f"Ошибка: БД не найдена по пути {DB_PATH}")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
