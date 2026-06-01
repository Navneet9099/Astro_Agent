import { useState, useRef, useEffect } from 'react';
import MessageBubble from './MessageBubble';
import ThinkingSteps from './ThinkingSteps';

export default function ChatWindow({ messages, loading, activeTools, onSendMessage }) {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);

  // Auto-scroll messages to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, activeTools]);

  const handleSend = () => {
    if (!input.trim() || loading) return;
    onSendMessage(input);
    setInput('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const selectSuggestion = (text) => {
    if (loading) return;
    onSendMessage(text);
  };

  const suggestions = [
    "What does Mars in Taurus signify?",
    "Tell me about Pisces tendencies.",
    "Why are my planet coordinates special?",
    "Give me today's Libra horoscope."
  ];

  return (
    <div className="chat-window">
      <div className="chat-header">
        <div className="chat-header-title">
          <span className="status-indicator"></span>
          <h2>AstroAgent Chat</h2>
        </div>
        <span style={{ fontSize: '0.8rem', color: '#d4af37', letterSpacing: '1px' }}>
          ✨ ANTHROPIC 3.5 SONNET
        </span>
      </div>

      <div className="messages-list">
        {messages.map((m, i) => (
          <MessageBubble key={i} message={m} />
        ))}
        
        {/* Real-time tool execution state */}
        <ThinkingSteps activeTools={activeTools} />

        {loading && activeTools.length === 0 && (
          <div className="message-row assistant">
            <div className="message-bubble" style={{ background: 'rgba(18, 14, 48, 0.65)' }}>
              <span className="star-pulsar">
                <span></span>
                <span></span>
                <span></span>
              </span>
              &nbsp;Tuning to celestial frequencies...
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-container">
        {/* Fast Suggestion Badges */}
        <div className="suggestion-chips">
          {suggestions.map((s, idx) => (
            <button
              key={idx}
              onClick={() => selectSuggestion(s)}
              disabled={loading}
              className="suggestion-chip"
            >
              {s}
            </button>
          ))}
        </div>

        <div className="chat-input-row">
          <input 
            type="text"
            className="chat-text-input"
            value={input}
            disabled={loading}
            placeholder="Or ask anything... e.g. What does Moon in Scorpio mean?"
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
          />
          <button 
            className="chat-send-btn" 
            onClick={handleSend}
            disabled={loading || !input.trim()}
          >
            ☄️
          </button>
        </div>
      </div>
    </div>
  );
}
