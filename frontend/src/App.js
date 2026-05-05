import React, { useState, useEffect } from 'react';
import axios from 'axios';
import DashboardChart from './components/DashboardChart';
import StatsPanel from './components/StatsPanel';
import './index.css';

const API_BASE_URL = process.env.REACT_APP_API_URL || '';

function App() {
  const [latestData, setLatestData] = useState(null);
  const [chartData, setChartData] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isConnected, setIsConnected] = useState(false);

  // Получение последних данных
  const fetchLatestData = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/latest`);
      setLatestData(response.data);
      setIsConnected(true);
      setError(null);
    } catch (err) {
      console.error('Ошибка получения последних данных:', err);
      setError('Не удалось подключиться к серверу');
      setIsConnected(false);
    }
  };

  // Получение данных для графика
  const fetchChartData = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/data?limit=100`);
      setChartData(response.data);
    } catch (err) {
      console.error('Ошибка получения данных графика:', err);
    }
  };

  // Получение статистики
  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/stats?hours=24`);
      setStats(response.data);
    } catch (err) {
      console.error('Ошибка получения статистики:', err);
    }
  };

  // Первичная загрузка
  useEffect(() => {
    const loadData = async () => {
      setLoading(true);
      await Promise.all([
        fetchLatestData(),
        fetchChartData(),
        fetchStats()
      ]);
      setLoading(false);
    };

    loadData();
  }, []);

  // Обновление данных в реальном времени (каждую секунду)
  useEffect(() => {
    const interval = setInterval(() => {
      fetchLatestData();
      fetchChartData();
    }, 1000);

    return () => clearInterval(interval);
  }, []);

  // Обновление статистики каждые 30 секунд
  useEffect(() => {
    const interval = setInterval(fetchStats, 30000);
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="container">
        <div className="loading">Загрузка данных...</div>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="header">
        <h1>Мониторинг потока воды</h1>
        <p>Давление и объём воды в реальном времени</p>
      </div>

      {error && <div className="error">{error}</div>}

      {/* Текущие значения */}
      <div className="status-bar">
        <div className={`status-card ${isConnected ? 'status-ok' : 'status-error'}`}>
          <h3>Статус</h3>
          <div className="value">
            {isConnected ? 'Подключено' : 'Нет соединения'}
          </div>
        </div>

        {latestData && (
          <>
            <div className="status-card status-ok">
              <h3>Текущее давление</h3>
              <div>
                <span className="value">{latestData.pressure?.toFixed(2)}</span>
                <span className="unit">bar</span>
              </div>
            </div>

            <div className="status-card status-ok">
              <h3>Объём воды</h3>
              <div>
                <span className="value">{latestData.volume?.toFixed(2)}</span>
                <span className="unit">L</span>
              </div>
            </div>

            <div className="status-card status-ok">
              <h3>Время обновления</h3>
              <div className="value" style={{ fontSize: '0.9em' }}>
                {new Date(latestData.timestamp).toLocaleTimeString('ru-RU')}
              </div>
            </div>
          </>
        )}
      </div>

      {/* Графики */}
      <div className="charts-grid">
        <DashboardChart
          title="Давление"
          data={chartData}
          dataKey="pressure"
          color="#2563eb"
          unit="bar"
        />
        <DashboardChart
          title="Объём"
          data={chartData}
          dataKey="volume"
          color="#0f766e"
          unit="L"
        />
      </div>

      {/* Статистика */}
      {stats && <StatsPanel stats={stats} />}
    </div>
  );
}

export default App;
