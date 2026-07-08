import './style.css';

const chatHistory = document.getElementById('chat-history');
const chatForm = document.getElementById('chat-form');
const queryInput = document.getElementById('query-input');
const sendBtn = document.getElementById('send-btn');
const presetBtns = document.querySelectorAll('.preset-btn');

// Base URL for Backend API
const API_BASE_URL = 'http://127.0.0.1:8000';

// Add new message bubble to history
function appendMessage(sender, content, sqlQuery = null) {
  const msgDiv = document.createElement('div');
  msgDiv.className = `message ${sender}-message`;
  
  let innerHTML = `<div class="message-bubble">${content}</div>`;
  
  if (sqlQuery) {
    innerHTML += `
      <div class="sql-container">
        <div class="sql-title">SQL Executed</div>
        <div class="sql-code">${sqlQuery}</div>
      </div>
    `;
  }
  
  msgDiv.innerHTML = innerHTML;
  chatHistory.appendChild(msgDiv);
  chatHistory.scrollTop = chatHistory.scrollHeight;
  return msgDiv;
}

// Add loading state bubble
function appendLoading() {
  const loadingDiv = document.createElement('div');
  loadingDiv.className = 'message agent-message loading-bubble';
  loadingDiv.innerHTML = `
    <div class="message-bubble">
      <div class="typing-dots">
        <span></span>
        <span></span>
        <span></span>
      </div>
    </div>
  `;
  chatHistory.appendChild(loadingDiv);
  chatHistory.scrollTop = chatHistory.scrollHeight;
  return loadingDiv;
}

// Send user query to Backend
async function handleQuery(query) {
  if (!query.trim()) return;
  
  // Disable inputs
  queryInput.disabled = true;
  sendBtn.disabled = true;
  
  // Append User message
  appendMessage('user', query);
  queryInput.value = '';
  
  // Append loading animation
  const loadingBubble = appendLoading();
  
  try {
    const response = await fetch(`${API_BASE_URL}/api/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ message: query }),
    });
    
    // Remove loading animation
    loadingBubble.remove();
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const data = await response.json();
    
    if (data.error) {
      appendMessage('agent', `⚠️ Database Error: ${data.error}`, data.sql_query);
    } else {
      appendMessage('agent', data.answer, data.sql_query);
    }
  } catch (error) {
    if (loadingBubble) loadingBubble.remove();
    appendMessage('agent', `❌ Error: Failed to communicate with the analytics agent backend. Make sure the FastAPI server is running on ${API_BASE_URL}.`);
    console.error('Fetch error:', error);
  } finally {
    queryInput.disabled = false;
    sendBtn.disabled = false;
    queryInput.focus();
  }
}

// Handle Form Submission
chatForm.addEventListener('submit', (e) => {
  e.preventDefault();
  handleQuery(queryInput.value);
});

// Handle Preset Clicks
presetBtns.forEach(btn => {
  btn.addEventListener('click', () => {
    const query = btn.getAttribute('data-query');
    handleQuery(query);
  });
});
