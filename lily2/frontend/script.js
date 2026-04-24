document.addEventListener('DOMContentLoaded', () => {
    const chatArea = document.getElementById('chat-area');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');

    const API_URL = '/agent/command';

    const appendMessage = (role, text) => {
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${role}`;

        const contentDiv = document.createElement('div');
        contentDiv.className = 'content';
        msgDiv.appendChild(contentDiv);

        chatArea.appendChild(msgDiv);
        chatArea.scrollTop = chatArea.scrollHeight;

        if (role === 'assistant') {
            typeEffect(contentDiv, text);
        } else {
            contentDiv.textContent = text;
        }
    };

    const typeEffect = (element, text) => {
        let i = 0;
        const interval = setInterval(() => {
            if (i < text.length) {
                element.textContent += text.charAt(i);
                i++;
                chatArea.scrollTop = chatArea.scrollHeight;
            } else {
                clearInterval(interval);
            }
        }, 20);
    };

    const handleSend = async () => {
        const text = userInput.value.trim();
        if (!text) return;

        // Clear input
        userInput.value = '';
        appendMessage('user', text);

        try {
            const response = await fetch(API_URL, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text })
            });

            if (!response.ok) throw new Error('Failed to connect to agent');

            const data = await response.json();
            appendMessage('assistant', data.response);

        } catch (error) {
            console.error('Error:', error);
            appendMessage('assistant', 'Error: Could not reach the digital cortex. System link failing.');
        }
    };

    sendBtn.addEventListener('click', handleSend);
    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleSend();
    });

    // Auto-focus input on load
    userInput.focus();
});
