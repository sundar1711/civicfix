/* VHNSNC Complaint Portal - Floating AI Chatbot Widget JS */

function toggleChatbot() {
    const drawer = document.getElementById('chatbot-drawer');
    if (drawer) {
        drawer.classList.toggle('active');
    }
}

async function sendChatMessage() {
    const input = document.getElementById('chat-input-field');
    const body = document.getElementById('chat-messages-body');
    if (!input || !body) return;

    const message = input.value.strip ? input.value.trim() : input.value;
    if (!message) return;

    // Append user message
    const userDiv = document.createElement('div');
    userDiv.className = 'chat-msg user';
    userDiv.innerText = message;
    body.appendChild(userDiv);

    input.value = '';
    body.scrollTop = body.scrollHeight;

    // Typing indicator
    const typingDiv = document.createElement('div');
    typingDiv.className = 'chat-msg bot';
    typingDiv.innerText = 'typing...';
    body.appendChild(typingDiv);
    body.scrollTop = body.scrollHeight;

    try {
        const response = await fetch('/api/chatbot/message', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: message, lang: currentLang || 'en' })
        });
        const data = await response.json();
        body.removeChild(typingDiv);

        const botDiv = document.createElement('div');
        botDiv.className = 'chat-msg bot';
        botDiv.innerHTML = data.reply ? data.reply.replace(/\n/g, '<br>') : 'Sorry, could not process query.';
        body.appendChild(botDiv);
        body.scrollTop = body.scrollHeight;
    } catch (e) {
        body.removeChild(typingDiv);
        const errDiv = document.createElement('div');
        errDiv.className = 'chat-msg bot';
        errDiv.innerText = 'Error connecting to AI service.';
        body.appendChild(errDiv);
    }
}
