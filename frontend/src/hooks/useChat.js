import { useState, useCallback } from 'react';

export default function useChat() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: '🔮 Welcome, seeker! I am AstroAgent, your guide to the stars. Share your birth coordinates (date, time, and city) above, or ask me any celestial questions, to begin your cosmic reading.' }
  ]);
  const [loading, setLoading] = useState(false);
  const [activeTools, setActiveTools] = useState([]);

  const sendMessage = useCallback(async (text) => {
    if (!text.trim()) return;

    const userMsg = { role: 'user', content: text };
    setMessages(prev => [...prev, userMsg]);
    setLoading(true);
    setActiveTools([]); // Reset tools tracking

    try {
      const chatHistory = messages.map(m => ({ role: m.role, content: m.content }));
      
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, history: chatHistory })
      });

      if (!response.ok) {
        throw new Error('Stellar communication channel failed.');
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder('utf-8');
      
      // Append a blank assistant message to stream into
      setMessages(prev => [...prev, { role: 'assistant', content: '' }]);
      
      let assistantText = '';
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        
        // Keep the last partial line in the buffer
        buffer = lines.pop() || '';

        for (const line of lines) {
          const cleanLine = line.trim();
          if (!cleanLine.startsWith('data: ')) continue;
          
          const rawData = cleanLine.replace(/^data:\s*/, '');
          if (rawData === '[DONE]') {
            // All tools completed when done
            setActiveTools(prev => prev.map(t => ({ ...t, status: 'completed' })));
            break;
          }

          try {
            const parsed = JSON.parse(rawData);
            
            if (parsed.type === 'tool_call') {
              // 1. Log and track tool execution
              const toolName = parsed.tool;
              setActiveTools(prev => {
                // If it already exists, mark previous completed, current active
                const updated = prev.map(t => ({ ...t, status: 'completed' }));
                const exists = updated.some(t => t.tool === toolName);
                if (exists) {
                  return updated.map(t => t.tool === toolName ? { ...t, status: 'active' } : t);
                } else {
                  return [...updated, { tool: toolName, status: 'active' }];
                }
              });
            } else if (parsed.content) {
              // 2. Stream content words
              assistantText += parsed.content;
              
              // Ensure that active tools are shown as completed when content streams
              setActiveTools(prev => prev.map(t => t.status === 'active' ? { ...t, status: 'completed' } : t));

              setMessages(prev => [
                ...prev.slice(0, -1),
                { role: 'assistant', content: assistantText }
              ]);
            }
          } catch (e) {
            console.error('SSE JSON parse error:', e);
          }
        }
      }
    } catch (error) {
      console.error('Chat error:', error);
      setMessages(prev => [
        ...prev.slice(0, -1),
        { role: 'assistant', content: `🔮 The cosmos is experiencing heavy interference: ${error.message || 'Stellar communication failed'}. Please align your connection and try again.` }
      ]);
    } finally {
      setLoading(false);
    }
  }, [messages]);

  return {
    messages,
    loading,
    activeTools,
    sendMessage
  };
}
