import React, { useState, useEffect } from 'react';
import { ticketAPI } from '../api';

function TicketList({ refreshTrigger }) {
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    category: '',
    priority: '',
    status: '',
    search: '',
  });
  
  // Fetch tickets
  const fetchTickets = async () => {
    setLoading(true);
    try {
      const data = await ticketAPI.getTickets(filters);
      setTickets(data);
    } catch (err) {
      console.error('Failed to fetch tickets:', err);
    } finally {
      setLoading(false);
    }
  };
  
  // Fetch on mount and when filters change
  useEffect(() => {
    fetchTickets();
  }, [filters, refreshTrigger]);
  
  // Handle filter changes
  const handleFilterChange = (e) => {
    const { name, value } = e.target;
    setFilters(prev => ({
      ...prev,
      [name]: value
    }));
  };
  
  // Handle status change
  const handleStatusChange = async (ticketId, newStatus) => {
    try {
      await ticketAPI.updateTicket(ticketId, { status: newStatus });
      // Refresh tickets
      fetchTickets();
    } catch (err) {
      console.error('Failed to update status:', err);
    }
  };
  
  // Format date
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };
  
  // Truncate description
  const truncateText = (text, maxLength = 150) => {
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
  };
  
  return (
    <div className="ticket-list">
      <h2>All Tickets</h2>
      
      {/* Filters */}
      <div className="filters">
        <div className="filter-group">
          <label>Search</label>
          <input
            type="text"
            name="search"
            value={filters.search}
            onChange={handleFilterChange}
            placeholder="Search title or description..."
          />
        </div>
        
        <div className="filter-group">
          <label>Category</label>
          <select
            name="category"
            value={filters.category}
            onChange={handleFilterChange}
          >
            <option value="">All Categories</option>
            <option value="billing">Billing</option>
            <option value="technical">Technical</option>
            <option value="account">Account</option>
            <option value="general">General</option>
          </select>
        </div>
        
        <div className="filter-group">
          <label>Priority</label>
          <select
            name="priority"
            value={filters.priority}
            onChange={handleFilterChange}
          >
            <option value="">All Priorities</option>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="critical">Critical</option>
          </select>
        </div>
        
        <div className="filter-group">
          <label>Status</label>
          <select
            name="status"
            value={filters.status}
            onChange={handleFilterChange}
          >
            <option value="">All Statuses</option>
            <option value="open">Open</option>
            <option value="in_progress">In Progress</option>
            <option value="resolved">Resolved</option>
            <option value="closed">Closed</option>
          </select>
        </div>
      </div>
      
      {/* Tickets */}
      {loading ? (
        <div style={{ textAlign: 'center', padding: '40px', color: '#999' }}>
          Loading tickets...
        </div>
      ) : tickets.length === 0 ? (
        <div className="no-tickets">
          <p>No tickets found</p>
          <small>Try adjusting your filters or create a new ticket</small>
        </div>
      ) : (
        <div className="tickets-container">
          {tickets.map(ticket => (
            <div key={ticket.id} className="ticket-card">
              <div className="ticket-header">
                <div>
                  <h3>{ticket.title}</h3>
                  <span className="ticket-id">Ticket #{ticket.id}</span>
                </div>
                <div className="ticket-badges">
                  <span className="badge badge-category">
                    {ticket.category}
                  </span>
                  <span className={`badge badge-priority-${ticket.priority}`}>
                    {ticket.priority}
                  </span>
                  <span className={`badge badge-status badge-status-${ticket.status}`}>
                    {ticket.status.replace('_', ' ')}
                  </span>
                </div>
              </div>
              
              <div className="ticket-description">
                {truncateText(ticket.description)}
              </div>
              
              <div className="ticket-footer">
                <span className="ticket-date">
                  Created: {formatDate(ticket.created_at)}
                </span>
                
                <select
                  className="status-selector"
                  value={ticket.status}
                  onChange={(e) => handleStatusChange(ticket.id, e.target.value)}
                  onClick={(e) => e.stopPropagation()}
                >
                  <option value="open">Open</option>
                  <option value="in_progress">In Progress</option>
                  <option value="resolved">Resolved</option>
                  <option value="closed">Closed</option>
                </select>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default TicketList;
