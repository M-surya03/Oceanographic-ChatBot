import React, { useState, useRef, useEffect } from 'react';
import { FaMicrophone, FaPaperPlane, FaBars, FaSun, FaMoon, FaDownload, FaShare, FaTrash, FaChartBar, FaClock } from 'react-icons/fa';
import '../styles/Chatbot_UI.css';
import axios from 'axios';

const Chatbot_UI = ({ user, onLogout }) => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const [isDarkMode, setIsDarkMode] = useState(false);
  const [activeTab, setActiveTab] = useState('chat');
  const chatContainerRef = useRef(null);
  const [conversations, setConversations] = useState([]);
  const [currentConversationId, setCurrentConversationId] = useState(Date.now());
  const [searchQuery, setSearchQuery] = useState('');

  const suggestionChips = [
    'Ocean pH levels in the Pacific',
    'Salinity changes Mediterranean Sea',
    'ARGO flots data Arctic Ocean',
    'Climate indicators Indian Ocean'
  ];

  const filteredConversations = conversations.filter(conv =>
    conv.title.toLowerCase().includes(searchQuery.toLowerCase())
  );

  useEffect(() => {
    // Add welcome message
    if (messages.length === 0) {
      setMessages([
        {
          type: 'bot',
          content: "Welcome to OceanChat! I'm your AI assistant for exploring oceanographic data. Ask me now."
        }
      ]);
    }
  }, []);

  useEffect(() => {
    // Auto-scroll to latest message
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTop = chatContainerRef.current.scrollHeight;
    }
  }, [messages]);

  const updateConversationHistory = (messages) => {
    // Find first user message for the title
    const firstUserMessage = messages.find(m => m.type === 'user');
    const title = firstUserMessage 
      ? firstUserMessage.content.slice(0, 30) + (firstUserMessage.content.length > 30 ? '...' : '')
      : 'New Conversation';

    setConversations(prev => {
      const existingConvIndex = prev.findIndex(c => c.id === currentConversationId);
      const updatedConv = {
        id: currentConversationId,
        title,
        messages: [...messages],
        timestamp: new Date().toLocaleTimeString()
      };

      if (existingConvIndex !== -1) {
        // Update existing conversation
        const newConvs = [...prev];
        newConvs[existingConvIndex] = updatedConv;
        return newConvs;
      } else {
        // Add new conversation
        return [updatedConv, ...prev];
      }
    });
  };

  const sendMessage = async (content) => {
    // Create user message with consistent structure
    const userMessage = { type: "user", content: content };
    
    // Update messages with user message
    setMessages(prevMessages => {
      const updatedMessages = [...prevMessages, userMessage];
      updateConversationHistory(updatedMessages);
      return updatedMessages;
    });

    try {
      const response = await axios.post("http://127.0.0.1:5000/api/chat", 
        { message: content },
        {
          headers: { 
            "Content-Type": "application/json" 
          }
        }
      );

      console.log("Bot Response:", response.data.response);

      // Add bot response with consistent structure
      const botMessage = { type: "bot", content: response.data.response };
      setMessages(prevMessages => {
        const updatedMessages = [...prevMessages, botMessage];
        updateConversationHistory(updatedMessages);
        return updatedMessages;
      });

    } catch (error) {
      console.error("Error sending message:", error);

      // Add error message with consistent structure
      const errorMessage = { type: "bot", content: "⚠️ Error: Unable to send message." };
      setMessages(prevMessages => {
        const updatedMessages = [...prevMessages, errorMessage];
        updateConversationHistory(updatedMessages);
        return updatedMessages;
      });
    }
  };

  useEffect(() => {
    console.log('Messages updated:', messages);
  }, [messages]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!inputMessage.trim()) return;

    sendMessage(inputMessage);
    setInputMessage('');
  };

  const handleChipClick = (suggestion) => {
    sendMessage(suggestion);
  };

  const toggleTheme = () => {
    setIsDarkMode(prev => !prev);
    document.documentElement.setAttribute('data-theme', !isDarkMode ? 'dark' : 'light');
  };

  const downloadConversation = () => {
    const text = messages
      .map(msg => `${msg.type}: ${msg.content}`)
      .join('\n\n');
    
    const blob = new Blob([text], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'conversation.txt';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const clearChat = () => {
    // Keep only the welcome message
    setMessages([
      {
        type: 'bot',
        content: "Welcome to OceanChat! I'm your AI assistant for exploring oceanographic data. Ask me now."
      }
    ]);
    setCurrentConversationId(Date.now());
  };

  const startNewChat = () => {
    // If current conversation has messages, update it in history first
    if (messages.length > 1) { // More than just welcome message
      updateConversationHistory(messages);
    }
    // Clear messages and create new conversation ID
    setMessages([
      {
        type: 'bot',
        content: "Welcome to OceanChat! I'm your AI assistant for exploring oceanographic data. Ask me now."
      }
    ]);
    setCurrentConversationId(Date.now());
  };

  const loadConversation = (conversation) => {
    // If current conversation has messages, update it in history first
    if (messages.length > 1) { // More than just welcome message
      updateConversationHistory(messages);
    }
    // Load selected conversation
    setMessages(conversation.messages);
    setCurrentConversationId(conversation.id);
  };

  return (
    <div className="chatbot-container">
      {/* Top Navigation */}
      <div className="top-nav">
        <div className="nav-left">
          <h1>OceanChat</h1>
        </div>
        <div className="nav-tabs">
          <button 
            className={`tab ${activeTab === 'conversation' ? 'active' : ''}`}
            onClick={() => setActiveTab('conversation')}
          >
            Conversation
          </button>
          <button 
            className={`tab ${activeTab === 'data-viz' ? 'active' : ''}`}
            onClick={() => setActiveTab('data-viz')}
          >
            Data Visualization
          </button>
          <button 
            className={`tab ${activeTab === 'research' ? 'active' : ''}`}
            onClick={() => setActiveTab('research')}
          >
            Research Hub
          </button>
          <button 
            className={`tab ${activeTab === 'developer' ? 'active' : ''}`}
            onClick={() => setActiveTab('developer')}
          >
            Developer
          </button>
        </div>
      </div>

      {/* Sidebar */}
      <div className={`sidebar ${isSidebarOpen ? 'open' : ''}`}>
        <button className="new-chat-btn" onClick={startNewChat}>+ New Chat</button>
        
        <input
          type="text"
          placeholder="Search conversations..."
          className="search-input"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
        />
        
        <div className="conversations">
          {filteredConversations.map(conv => (
            <div 
              key={conv.id} 
              className={`conversation-item ${conv.id === currentConversationId ? 'active' : ''}`}
              onClick={() => loadConversation(conv)}
            >
              <div className="conversation-title">{conv.title}</div>
              <div className="conversation-time"><FaClock /> {conv.timestamp}</div>
            </div>
          ))}
        </div>

        <div className="sidebar-footer">
          <button className="theme-toggle" onClick={toggleTheme}>
            {isDarkMode ? <><FaSun /> Light Mode</> : <><FaMoon /> Dark Mode</>}
          </button>
          <div className="profile-section">
            <div className="user-info">
              <span>{user?.email}</span>
            </div>
            <button className="logout-btn" onClick={onLogout}>
              Logout
            </button>
          </div>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="main-content">
        <div className="chat-header">
          <button 
            className="sidebar-toggle"
            onClick={() => setIsSidebarOpen(prev => !prev)}
          >
            <FaBars />
          </button>
          <h2>Chat</h2>
        </div>

        <div className="chat-container" ref={chatContainerRef}>
          {messages.map((message, index) => (
            <div key={index} className={`message ${message.type}`}>
              <div className="message-content">
                {message.content || message.text || 'No content'}
              </div>
            </div>
          ))}

          {messages.length === 1 && (
            <div className="suggestion-chips">
              {suggestionChips.map((chip, index) => (
                <button
                  key={index}
                  className="chip"
                  onClick={() => handleChipClick(chip)}
                >
                  {chip}
                </button>
              ))}
            </div>
          )}
        </div>

        <form className="input-form" onSubmit={handleSubmit}>
          <input
            type="text"
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            placeholder="Ask me about ocean data, ARGO floats, or any oceanographic questions..."
          />
          <button type="button" className="mic-button"><FaMicrophone /></button>
          <button type="submit" className="send-button" ><FaPaperPlane /></button>
        </form>
      </div>

      {/* Right Panel */}
      <div className="right-panel">
        <div className="quick-actions">
          <button onClick={downloadConversation}><FaDownload /> Download</button>
          <button onClick={() => navigator.clipboard.writeText(window.location.href)}>
            <FaShare /> Share
          </button>
          <button onClick={clearChat}><FaTrash /> Clear Chat</button>
          <button><FaChartBar /> View Data</button>
        </div>
      </div>
    </div>
  );
};

export default Chatbot_UI;