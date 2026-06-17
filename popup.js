document.addEventListener('DOMContentLoaded', () => {
  const videoIdElement = document.getElementById('video-id');
  const chatBox = document.getElementById('chat-box');
  const userInput = document.getElementById('user-input');
  const sendBtn = document.getElementById('send-btn');
  
  let currentVideoId = null;

  // 1. Get the current active tab
  chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    const currentTab = tabs[0];
    
    if (currentTab && currentTab.url) {
      const url = currentTab.url;

      // 2. Check if it's a valid YouTube video URL
      if (url.includes("youtube.com/watch")) {
        const urlParams = new URLSearchParams(new URL(url).search);
        currentVideoId = urlParams.get('v');

        if (currentVideoId) {
          videoIdElement.textContent = currentVideoId;
          // Enable chat inputs since we are on a valid video
          userInput.disabled = false;
          sendBtn.disabled = false;
        } else {
          videoIdElement.textContent = "No Video ID found.";
        }
      } else {
        videoIdElement.textContent = "Not on a YouTube video page.";
        appendMessage("bot", "Please open a YouTube video to use this chatbot.");
      }
    }
  });

  // 3. Handle sending messages
  sendBtn.addEventListener('click', handleUserMessage);
  userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') handleUserMessage();
  });

  function handleUserMessage() {
    const text = userInput.value.trim();
    if (!text) return;

    appendMessage('user', text);
    userInput.value = '';

    // Simulated Bot Response / Placeholder for LangChain connection
    appendMessage('bot', 'Thinking...');
    
    // Call your LangChain model function here
    sendMessageToLangChain(currentVideoId, text);
  }

  function appendMessage(sender, text) {
    // Remove "Thinking..." temporary message if it exists when real reply comes
    if (sender === 'bot' && text !== 'Thinking...') {
      const thinkingNotes = chatBox.querySelectorAll('.message.bot');
      if(thinkingNotes.length > 0 && thinkingNotes[thinkingNotes.length - 1].textContent === 'Thinking...') {
        thinkingNotes[thinkingNotes.length - 1].remove();
      }
    }

    const msgDiv = document.createElement('div');
    msgDiv.classList.add('message', sender);
    msgDiv.textContent = text;
    chatBox.appendChild(msgDiv);
    chatBox.scrollTop = chatBox.scrollHeight; // Auto scroll to bottom
  }

  // --- COALB LANGCHAIN INTEGRATION VIA NGROK ---
async function sendMessageToLangChain(videoId, userPrompt) {
  try {
    // //colab link
    // const colabBaseUrl = 'https://crimp-amusing-outsource.ngrok-free.dev'; 
    // popup.js ke andar bas is ek line ko change karein:
    const colabBaseUrl = 'http://127.0.0.1:5000';

    const response = await fetch(`${colabBaseUrl}/api/chat`, {
      method: 'POST',
      headers: { 
        'Content-Type': 'application/json' 
      },
      body: JSON.stringify({ 
        videoId: videoId, 
        message: userPrompt 
      })
    });

    const data = await response.json();
    
    if (data.reply) {
      appendMessage('bot', data.reply);
    } else {
      appendMessage('bot', 'Colab backend se khali response mila.');
    }

  } catch (error) {
    appendMessage('bot', 'Google Colab se connect nahi ho pa rha hai. Check karein ki cell running hai ya nahi.');
    console.error("Connection Error:", error);
  }
}
});