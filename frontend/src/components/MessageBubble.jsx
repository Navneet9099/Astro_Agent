import React from 'react';
import ReactMarkdown from 'react-markdown';

export default function MessageBubble({ message }) {
  const isUser = message.role === 'user';
  const isAI = message.role === 'assistant';
  
  return (
    <div className={`message-row ${isUser ? 'user' : 'assistant'}`}>
      <div className={`message-bubble ${isAI ? 'ai-message' : 'user-message'}`}>
        {!isUser && <span style={{ position: 'absolute', top: '-10px', left: '16px', fontSize: '0.8rem', color: '#a69bbd', background: '#120e30', padding: '2px 8px', borderRadius: '8px', border: '1px solid rgba(255,255,255,0.08)' }}>🔮 AI ASTROLOGER</span>}
        {isUser && <span style={{ position: 'absolute', top: '-10px', right: '16px', fontSize: '0.8rem', color: '#d4af37', background: '#361559', padding: '2px 8px', borderRadius: '8px', border: '1px solid rgba(212,175,55,0.2)' }}>✨ YOU</span>}
        <div className="message-content" style={{ marginTop: '4px' }}>
          {isUser ? (
            <p>{message.content}</p>
          ) : (
            <ReactMarkdown>{message.content}</ReactMarkdown>
          )}
        </div>
      </div>
    </div>
  );
}
