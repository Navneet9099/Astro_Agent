import BirthForm from './components/BirthForm';
import ChatWindow from './components/ChatWindow';
import useChat from './hooks/useChat';

export default function App() {
  const { messages, loading, activeTools, sendMessage } = useChat();

  return (
    <div className="app-container">
      {/* Sidebar: Capturing coordinates & branding */}
      <aside className="sidebar">
        <div className="sidebar-header">
          <span className="logo-icon">🪐</span>
          <h1>AstroAgent</h1>
          <p>Cosmic Guide 2.0</p>
        </div>

        {/* Dynamic birth data form */}
        <BirthForm onSubmit={sendMessage} loading={loading} />

        {/* Footer info/credits */}
        <footer className="footer-credits">
          Designed for <span style={{ color: '#d4af37' }}>Antigravity 2.0</span><br />
          Pair programmed in <span style={{ color: '#00f0ff' }}>May 2026</span>
        </footer>
      </aside>

      {/* Main chat window displaying the conversation */}
      <main style={{ height: '100%' }}>
        <ChatWindow 
          messages={messages} 
          loading={loading} 
          activeTools={activeTools} 
          onSendMessage={sendMessage} 
        />
      </main>
    </div>
  );
}
