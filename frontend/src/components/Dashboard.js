import React, { useState, useEffect } from 'react';
import { ticketAPI } from '../api';

function Dashboard({ refreshTrigger }) {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  
  // Fetch stats
  const fetchStats = async () => {
    setLoading(true);
    try {
      const data = await ticketAPI.getStats();
      setStats(data);
    } catch (err) {
      console.error('Failed to fetch stats:', err);
    } finally {
      setLoading(false);
    }
  };
  
  // Fetch on mount and when refreshTrigger changes
  useEffect(() => {
    fetchStats();
  }, [refreshTrigger]);
  
  if (loading) {
    return (
      <div className="dashboard">
        <h2>Statistics Dashboard</h2>
        <div style={{ textAlign: 'center', padding: '40px', color: '#999' }}>
          Loading statistics...
        </div>
      </div>
    );
  }
  
  if (!stats) {
    return null;
  }
  
  return (
    <div className="dashboard">
      <h2>Statistics Dashboard</h2>
      
      {/* Main Stats */}
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Tickets</h3>
          <p>{stats.total_tickets}</p>
        </div>
        
        <div className="stat-card">
          <h3>Open Tickets</h3>
          <p>{stats.open_tickets}</p>
        </div>
        
        <div className="stat-card">
          <h3>Avg Per Day</h3>
          <p>{stats.avg_tickets_per_day}</p>
        </div>
      </div>
      
      {/* Breakdowns */}
      <div className="breakdown-grid">
        {/* Priority Breakdown */}
        <div className="breakdown-card">
          <h3>Priority Breakdown</h3>
          {Object.entries(stats.priority_breakdown).map(([priority, count]) => (
            <div key={priority} className="breakdown-item">
              <span style={{ textTransform: 'capitalize', fontWeight: '600' }}>
                {priority}
              </span>
              <span style={{ 
                fontSize: '1.2rem', 
                fontWeight: 'bold',
                color: priority === 'critical' ? '#c62828' : 
                       priority === 'high' ? '#e65100' : 
                       priority === 'medium' ? '#f57c00' : '#558b2f'
              }}>
                {count}
              </span>
            </div>
          ))}
        </div>
        
        {/* Category Breakdown */}
        <div className="breakdown-card">
          <h3>Category Breakdown</h3>
          {Object.entries(stats.category_breakdown).map(([category, count]) => (
            <div key={category} className="breakdown-item">
              <span style={{ textTransform: 'capitalize', fontWeight: '600' }}>
                {category}
              </span>
              <span style={{ fontSize: '1.2rem', fontWeight: 'bold', color: '#667eea' }}>
                {count}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
