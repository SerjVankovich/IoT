import React from 'react';

const StatsPanel = ({ stats }) => {
  const statItems = [
    { label: 'Записей', value: stats.count },
    { label: 'Среднее давление', value: `${stats.avg_pressure} bar` },
    { label: 'Макс. давление', value: `${stats.max_pressure} bar` },
    { label: 'Мин. давление', value: `${stats.min_pressure} bar` },
    { label: 'Изменение объёма', value: `${stats.volume_change} L` },
    { label: 'Макс. объём', value: `${stats.max_volume} L` }
  ];

  return (
    <div className="chart-card">
      <h2>Статистика за последние 24 часа</h2>
      <div className="stats-grid">
        {statItems.map((item, index) => (
          <div key={index} className="stat-item">
            <h4>{item.label}</h4>
            <div className="value">{item.value}</div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default StatsPanel;
