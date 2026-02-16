import React, { useState } from 'react';
import TicketForm from './components/TicketForm';
import TicketList from './components/TicketList';
import Dashboard from './components/Dashboard';

function App() {
  // State to trigger refresh when new ticket is created
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  
  // Handle new ticket creation
  const handleTicketCreated = (newTicket) => {
    // Trigger refresh of ticket list and dashboard
    setRefreshTrigger(prev => prev + 1);
  };
  
  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <h1>🎫 Support Ticket System</h1>
        <p>Submit and manage support tickets with AI-powered categorization</p>
      </header>
      
      {/* Ticket Form */}
      <TicketForm onTicketCreated={handleTicketCreated} />
      
      {/* Dashboard */}
      <Dashboard refreshTrigger={refreshTrigger} />
      
      {/* Ticket List */}
      <TicketList refreshTrigger={refreshTrigger} />
    </div>
  );
}

export default App;
