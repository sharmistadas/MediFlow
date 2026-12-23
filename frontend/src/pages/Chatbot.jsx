import { useEffect, useRef, useState } from 'react';
import { FaPaperPlane, FaRobot, FaTrash, FaUser } from 'react-icons/fa';
import Alert from '../components/Alert';
import Loader from '../components/Loader';
import SourceList from '../components/SourceList';
import { errorMessage } from '../services/api';
import * as chatService from '../services/chatService';

const SUGGESTIONS = [
  'Where is the hospital located?',
  'Which departments are available?',
  'How can I book an appointment?',
  'What documents should I bring?',
  'How can I cancel my appointment?',
  'What facilities are available?',
];

const WELCOME = {
  role: 'assistant',
  content: 'Hello! I am the MediFlow enquiry assistant. I answer general hospital questions using the hospital knowledge base. I cannot diagnose, prescribe or recommend treatment. This is an independent educational project.',
  sources: [],
};

export default function Chatbot() {
  const [sessionKey] = useState(() => localStorage.getItem('mediflow_chat_session') || `session-${Date.now()}`);
  const [messages, setMessages] = useState([WELCOME]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [historyLoading, setHistoryLoading] = useState(true);
  const endRef = useRef(null);

  useEffect(() => {
    localStorage.setItem('mediflow_chat_session', sessionKey);
    chatService.getHistory(sessionKey)
      .then((rows) => { if (rows.length) setMessages(rows); })
      .catch(() => {})
      .finally(() => setHistoryLoading(false));
  }, [sessionKey]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const send = async (text) => {
    const question = (text || input).trim();
    if (!question || loading) return;
    setInput('');
    setError('');
    setMessages((prev) => [...prev, { role: 'user', content: question, sources: [] }]);
    setLoading(true);
    try {
      const result = await chatService.sendMessage(question, sessionKey);
      setMessages((prev) => [...prev, {
        role: 'assistant', content: result.answer, sources: result.sources, mode: result.mode,
      }]);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const clear = async () => {
    try {
      await chatService.clearHistory(sessionKey);
      setMessages([WELCOME]);
      setError('');
    } catch (err) {
      setError(errorMessage(err));
    }
  };

  return (
    <>
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div><h2 className="mf-page-title">AI Patient Enquiry</h2><p className="mf-subtitle mb-0">General hospital enquiry assistant powered by SQL-backed document retrieval</p></div>
        <button className="btn btn-outline-danger" onClick={clear}><FaTrash className="me-2" />Clear conversation</button>
      </div>
      <Alert message={error} onClose={() => setError('')} />
      <div className="mf-chat-layout">
        <div>
          <div className="mf-chat-box">
            {historyLoading ? <Loader label="Loading conversation..." /> : messages.map((message, index) => (
              <div key={index} className={`mf-bubble ${message.role}`}>
                <div className="d-flex align-items-center gap-2 mb-1 small opacity-75">
                  {message.role === 'assistant' ? <FaRobot /> : <FaUser />}
                  <strong>{message.role === 'assistant' ? 'MediFlow Assistant' : 'You'}</strong>
                </div>
                <div style={{ whiteSpace: 'pre-wrap' }}>{message.content}</div>
                <SourceList sources={message.sources} />
              </div>
            ))}
            {loading && <div className="mf-bubble assistant mf-typing"><span /><span /><span /></div>}
            <div ref={endRef} />
          </div>
          <form className="input-group mt-3" onSubmit={(e) => { e.preventDefault(); send(); }}>
            <input className="form-control" placeholder="Ask about hospital services, departments, appointments..." value={input} onChange={(e) => setInput(e.target.value)} maxLength={2000} />
            <button className="btn btn-primary" disabled={loading || !input.trim()}><FaPaperPlane className="me-2" />Send</button>
          </form>
        </div>
        <aside>
          <div className="mf-card mb-3">
            <h6 className="fw-bold">Suggested questions</h6>
            <div className="d-flex flex-wrap gap-2">
              {SUGGESTIONS.map((question) => (
                <button key={question} type="button" className="mf-suggestion" onClick={() => send(question)} disabled={loading}>{question}</button>
              ))}
            </div>
          </div>
          <div className="mf-card">
            <h6 className="fw-bold">Safety notice</h6>
            <p className="mf-subtitle small mb-2">The assistant uses retrieved hospital knowledge only. It never provides medical diagnosis, prescriptions or treatment recommendations.</p>
            <p className="mf-subtitle small mb-0">No private patient records are used for general questions.</p>
          </div>
        </aside>
      </div>
    </>
  );
}
