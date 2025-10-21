const msgsEl = document.getElementById('msgs');
const inputEl = document.getElementById('message');
const sendBtn = document.getElementById('send');

// Sidebar elements
const newChatBtn = document.getElementById('newChatBtn');
const searchInput = document.getElementById('searchChat');
const chatList = document.getElementById('chatList');
const welcomeScreen = document.getElementById('welcome-screen');

let hasStartedChat = false;
let chats = JSON.parse(localStorage.getItem('chats')) || [];
let currentSessionId = localStorage.getItem('session_id') || null;

// ====== Message Rendering ======

// Append user message
function appendUser(text) {
  const el = document.createElement('div');
  el.className = 'bubble user';
  el.textContent = text;
  msgsEl.appendChild(el);
  msgsEl.scrollTop = msgsEl.scrollHeight;
}

// Append bot message with optional metadata
function appendBot(text, meta) {
  const wrapper = document.createElement('div');
  const el = document.createElement('div');
  el.className = 'bubble bot';
  el.textContent = text;
  wrapper.appendChild(el);

  if (meta && (meta.file || meta.page)) {
    const m = document.createElement('div');
    m.className = 'meta';
    m.textContent = `Source: ${meta.file || 'unknown'} ${meta.page ? ' - page ' + meta.page : ''}`;
    wrapper.appendChild(m);
  }

  if (text.endsWith('...')) {
    const moreBtn = document.createElement('button');
    moreBtn.className = 'small-btn';
    moreBtn.textContent = 'Do I explain more';
    moreBtn.onclick = () => {
      sendMessage('Please explain more about: ' + (meta && meta.file ? `${meta.file} page ${meta.page || ''}` : 'the above topic'));
    };
    wrapper.appendChild(moreBtn);
  }

  msgsEl.appendChild(wrapper);
  msgsEl.scrollTop = msgsEl.scrollHeight;
}

// ====== Session & API Handling ======

function getSessionId() {
  return localStorage.getItem('session_id');
}

async function sendMessage(text) {
  if (!text) return;

  // ✅ Hide welcome screen on first message
  if (!hasStartedChat) {
    welcomeScreen.classList.add('hidden');
    hasStartedChat = true;
  }

  appendUser(text);

  let session_id = getSessionId();
  const payload = { message: text };
  if (session_id) payload.session_id = session_id;

  try {
    const res = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    const data = await res.json();
    if (data.session_id && !session_id) {
      localStorage.setItem('session_id', data.session_id);
      currentSessionId = data.session_id;
    }

    const reply = data.reply || 'No reply';
    appendBot(reply, data.meta || {});

    saveChat(text, reply);
    renderChatList();

  } catch (e) {
    appendBot('Network error: ' + e.message, {});
  }
}

// ====== Chat History ======

function saveChat(userMsg, botMsg) {
  chats.push({
    id: Date.now(),
    session: currentSessionId,
    user: userMsg,
    bot: botMsg
  });
  localStorage.setItem('chats', JSON.stringify(chats));
}

// Render sidebar chat list
function renderChatList(filtered = null) {
  const list = filtered || chats;
  chatList.innerHTML = '';

  if (list.length === 0) {
    const li = document.createElement('li');
    li.textContent = 'No chats yet';
    chatList.appendChild(li);
    return;
  }

  list.slice().reverse().forEach(chat => {
    const li = document.createElement('li');
    li.textContent = chat.user.slice(0, 40) + '...';
    li.onclick = () => loadChat(chat);
    chatList.appendChild(li);
  });
}

// Load a past chat into view
function loadChat(chat) {
  msgsEl.innerHTML = '';
  appendUser(chat.user);
  appendBot(chat.bot);
}

// ====== Sidebar Events ======

// New chat button
newChatBtn.addEventListener('click', () => {
  msgsEl.innerHTML = '';
  localStorage.removeItem('session_id');
  currentSessionId = null;
  appendBot('👋 New chat started. How can I help you?', {});
});

// Search chat list
searchInput.addEventListener('input', (e) => {
  const q = e.target.value.toLowerCase();
  const filtered = chats.filter(c => c.user.toLowerCase().includes(q) || c.bot.toLowerCase().includes(q));
  renderChatList(filtered);
});

// ====== Main Input Events ======
sendBtn.addEventListener('click', () => {
  console.log("Send button clicked");
  const t = inputEl.value.trim();
  if (!t) return;
  inputEl.value = '';
  sendMessage(t);
});

inputEl.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') sendBtn.click();
});

// ====== Init ======
appendBot('Hello Saathhi 🤝, How can I help you!', {});
renderChatList();

// ====== Session Management Functions ====== (needed to be fixed)
fetch(`/session/delete/${session_id}`, { method: "DELETE" })
  .then(() => loadSessions());




// async function clearHistory() {
//   try {
//     await fetch('/clear_history', { method: 'POST' });
//     chats = [];
//     msgsEl.innerHTML = '';
//     renderChatList();
//   } catch (e) {
//     console.error('Clear history failed', e);
//   }
// }


// const msgsEl = document.getElementById('msgs');
// const inputEl = document.getElementById('message');
// const sendBtn = document.getElementById('send');

// // Sidebar elements
// const newChatBtn = document.getElementById('newChatBtn');
// const searchInput = document.getElementById('searchChat');
// const chatList = document.getElementById('chatList');
// const welcomeScreen = document.getElementById('welcome-screen');

// let hasStartedChat = false;
// let chats = []; // we will fetch from server instead of localStorage
// let currentSessionId = null;

// // ====== Message Rendering ======
// function appendUser(text) {
//   const el = document.createElement('div');
//   el.className = 'bubble user';
//   el.textContent = text;
//   msgsEl.appendChild(el);
//   msgsEl.scrollTop = msgsEl.scrollHeight;
// }

// function appendBot(text, meta) {
//   const wrapper = document.createElement('div');
//   const el = document.createElement('div');
//   el.className = 'bubble bot';
//   el.textContent = text;
//   wrapper.appendChild(el);

//   if (meta && meta.sources) {
//     meta.sources.forEach(src => {
//       const m = document.createElement('div');
//       m.className = 'meta';
//       m.textContent = `Source: ${src.file || 'unknown'}${src.page ? ' - page ' + src.page : ''}`;
//       wrapper.appendChild(m);
//     });
//   }

//   msgsEl.appendChild(wrapper);
//   msgsEl.scrollTop = msgsEl.scrollHeight;
// }

// // ====== Chat API ======
// async function sendMessage(text) {
//   if (!text) return;

//   if (!hasStartedChat) {
//     welcomeScreen.classList.add('hidden');
//     hasStartedChat = true;
//   }

//   appendUser(text);

//   try {
//     const res = await fetch('/chat', {
//       method: 'POST',
//       headers: { 'Content-Type': 'application/json' },
//       body: JSON.stringify({ message: text, session_id: currentSessionId })
//     });

//     const data = await res.json();
//     if (res.status !== 200) {
//       appendBot(`Error: ${data.reply || 'Unknown error'}`, {});
//       return;
//     }

//     // Update session id
//     if (data.session_id && !currentSessionId) {
//       currentSessionId = data.session_id;
//     }

//     appendBot(data.reply, data.meta);

//     // Fetch and render updated chat history
//     await fetchHistory();
//   } catch (e) {
//     appendBot('Network error: ' + e.message, {});
//   }
// }

// // ====== Fetch Chat History from Server ======
// async function fetchHistory() {
//   if (!currentSessionId) return;
//   try {
//     const res = await fetch('/history');
//     const data = await res.json();
//     if (data.history) {
//       chats = data.history;
//       renderChatList();
//     }
//   } catch (e) {
//     console.error('Failed to fetch history:', e);
//   }
// }

// // ====== Sidebar: Render Chat List ======
// function renderChatList(filtered = null) {
//   const list = filtered || chats;
//   chatList.innerHTML = '';

//   if (list.length === 0) {
//     chatList.innerHTML = '<li>No chats yet</li>';
//     return;
//   }

//   list.slice().reverse().forEach(chat => {
//     const li = document.createElement('li');
//     const displayText = chat.message.length > 40 ? chat.message.slice(0, 40) + '...' : chat.message;
//     li.textContent = displayText;
//     li.onclick = () => loadChat(chat);
//     chatList.appendChild(li);
//   });
// }

// // Load a single chat into view
// function loadChat(chat) {
//   msgsEl.innerHTML = '';
//   appendUser(chat.role === 'user' ? chat.message : '');
//   appendBot(chat.role === 'bot' ? chat.message : '', {});
// }

// // ====== Sidebar Events ======

// // Start new chat
// newChatBtn.addEventListener('click', async () => {
//   msgsEl.innerHTML = '';
//   currentSessionId = null;
//   hasStartedChat = false;
//   appendBot('👋 New chat started. How can I help you?', {});
// });

// // Search chat
// searchInput.addEventListener('input', (e) => {
//   const q = e.target.value.toLowerCase();
//   const filtered = chats.filter(c => c.message.toLowerCase().includes(q));
//   renderChatList(filtered);
// });

// // ====== Input Events ======
// sendBtn.addEventListener('click', () => {
//   const t = inputEl.value.trim();
//   if (!t) return;
//   inputEl.value = '';
//   sendMessage(t);
// });

// inputEl.addEventListener('keydown', (e) => {
//   if (e.key === 'Enter') sendBtn.click();
// });

// // ====== Session Deletion & Clearing History ======
// async function deleteSession(session_id) {
//   if (!session_id) return;
//   try {
//     await fetch(`/session/delete/${session_id}`, { method: 'DELETE' });
//     chats = [];
//     msgsEl.innerHTML = '';
//     renderChatList();
//   } catch (e) {
//     console.error('Delete session failed', e);
//   }
// }

// async function clearHistory() {
//   try {
//     await fetch('/clear_history', { method: 'POST' });
//     chats = [];
//     msgsEl.innerHTML = '';
//     renderChatList();
//   } catch (e) {
//     console.error('Clear history failed', e);
//   }
// }

// // ====== Init ======
// appendBot('Hello — How can I help you.', {});
// fetchHistory();




