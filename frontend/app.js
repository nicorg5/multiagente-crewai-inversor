const sendBtn = document.getElementById('send-btn');
const tickerInput = document.getElementById('ticker-input');
const userInput = document.getElementById('user-input');
const chatWindow = document.getElementById('chat-window');
const loader = document.getElementById('loader');

async function analyzeStock() {
    const ticker = tickerInput.value.trim().toUpperCase() || null;
    const question = userInput.value.trim();

    if (!question) {
        alert('Por favor, introduce tu consulta.');
        return;
    }

    // Add user message to chat
    addMessage(question, 'user');

    // Clear inputs and show loader
    userInput.value = '';
    loader.classList.remove('hidden');
    sendBtn.disabled = true;

    try {
        const response = await fetch('http://localhost:8000/api/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ ticker, question }),
        });

        const data = await response.json();

        if (data.status === 'success') {
            addMessage(data.result, 'agent-result');
        } else {
            addMessage('Error: ' + data.detail, 'system');
        }
    } catch (error) {
        addMessage('Error conectando con el servidor. Asegúrate de que el backend esté corriendo.', 'system');
        console.error(error);
    } finally {
        loader.classList.add('hidden');
        sendBtn.disabled = false;
    }
}

function addMessage(text, type) {
    const msgDiv = document.createElement('div');
    msgDiv.classList.add('message', type);

    // Convert newlines to breaks for basic markdown-like rendering
    msgDiv.innerHTML = text.replace(/\n/g, '<br>');

    chatWindow.appendChild(msgDiv);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

sendBtn.addEventListener('click', analyzeStock);

userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') analyzeStock();
});
