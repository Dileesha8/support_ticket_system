import React, { useState } from 'react';
import { ticketAPI } from '../api';

function TicketForm({ onTicketCreated }) {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    category: 'general',
    priority: 'medium',
  });
  
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isClassifying, setIsClassifying] = useState(false);
  const [showSuccess, setShowSuccess] = useState(false);
  const [error, setError] = useState('');
  
  // Handle input changes
  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };
  
  // Handle description blur - trigger LLM classification
  const handleDescriptionBlur = async () => {
    if (formData.description.trim().length > 10) {
      await classifyDescription();
    }
  };
  
  // Classify description using LLM
  const classifyDescription = async () => {
    if (!formData.description.trim()) return;
    
    setIsClassifying(true);
    try {
      const classification = await ticketAPI.classifyTicket(formData.description);
      
      // Update form with suggestions
      setFormData(prev => ({
        ...prev,
        category: classification.suggested_category,
        priority: classification.suggested_priority,
      }));
    } catch (err) {
      console.error('Classification failed:', err);
      // Continue with defaults - don't show error to user
    } finally {
      setIsClassifying(false);
    }
  };
  
  // Handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    
    // Validate
    if (!formData.title.trim()) {
      setError('Title is required');
      return;
    }
    
    if (!formData.description.trim()) {
      setError('Description is required');
      return;
    }
    
    if (formData.title.length > 200) {
      setError('Title must be 200 characters or less');
      return;
    }
    
    setIsSubmitting(true);
    
    try {
      const newTicket = await ticketAPI.createTicket(formData);
      
      // Show success message
      setShowSuccess(true);
      setTimeout(() => setShowSuccess(false), 3000);
      
      // Clear form
      setFormData({
        title: '',
        description: '',
        category: 'general',
        priority: 'medium',
      });
      
      // Notify parent component
      if (onTicketCreated) {
        onTicketCreated(newTicket);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create ticket');
    } finally {
      setIsSubmitting(false);
    }
  };
  
  return (
    <div className="ticket-form">
      <h2>Submit a Support Ticket</h2>
      
      {showSuccess && (
        <div className="success-message">
          ✓ Ticket created successfully!
        </div>
      )}
      
      {error && (
        <div className="error-message" style={{
          background: '#f44336',
          color: 'white',
          padding: '15px',
          borderRadius: '6px',
          marginBottom: '20px'
        }}>
          {error}
        </div>
      )}
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="title">
            Title <span style={{ color: 'red' }}>*</span>
          </label>
          <input
            type="text"
            id="title"
            name="title"
            value={formData.title}
            onChange={handleChange}
            placeholder="Brief summary of your issue"
            maxLength="200"
            required
          />
          <small style={{ color: '#999', fontSize: '0.85rem' }}>
            {formData.title.length}/200 characters
          </small>
        </div>
        
        <div className="form-group">
          <label htmlFor="description">
            Description <span style={{ color: 'red' }}>*</span>
            {isClassifying && (
              <span className="loading-indicator">
                🤖 AI is analyzing...
              </span>
            )}
          </label>
          <textarea
            id="description"
            name="description"
            value={formData.description}
            onChange={handleChange}
            onBlur={handleDescriptionBlur}
            placeholder="Describe your problem in detail..."
            required
          />
          <small style={{ color: '#999', fontSize: '0.85rem' }}>
            Our AI will automatically suggest a category and priority based on your description
          </small>
        </div>
        
        <div className="form-row">
          <div className="form-group">
            <label htmlFor="category">
              Category <span style={{ color: 'red' }}>*</span>
            </label>
            <select
              id="category"
              name="category"
              value={formData.category}
              onChange={handleChange}
              required
            >
              <option value="billing">Billing</option>
              <option value="technical">Technical</option>
              <option value="account">Account</option>
              <option value="general">General</option>
            </select>
          </div>
          
          <div className="form-group">
            <label htmlFor="priority">
              Priority <span style={{ color: 'red' }}>*</span>
            </label>
            <select
              id="priority"
              name="priority"
              value={formData.priority}
              onChange={handleChange}
              required
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="critical">Critical</option>
            </select>
          </div>
        </div>
        
        <button
          type="submit"
          className="btn btn-primary"
          disabled={isSubmitting || isClassifying}
        >
          {isSubmitting ? 'Submitting...' : 'Submit Ticket'}
        </button>
      </form>
    </div>
  );
}

export default TicketForm;
