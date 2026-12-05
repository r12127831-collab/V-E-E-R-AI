
const chatBox = document.getElementById("chatBox");
const messageInput = document.getElementById("message");
const sendBtn = document.getElementById("sendBtn");
const newChat = document.getElementById("newChat");

// Backend URL deployment પછી અહીં મૂકવો
const API_URL = "https://v-e-e-r-ai-1.onrender.com/chat";

let history = [];

function addMessage(text, sender) {
  const div = document.createElement("div");
  div.className = "message " + sender;
  div.textContent = text;
  chatBox.appendChild(div);
  chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {
  const message = messageInput.value.trim();

  if (!message) return;

  messageInput.value = "";
  addMessage(message, "user");

  const loading = document.createElement("div");
  loading.className = "message bot";
  loading.textContent = "VEER AI is thinking...";
  chatBox.appendChild(loading);

  sendBtn.disabled = true;

  try {
    const response = await fetch(API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        message: message,
        history: history
      })
    });

    if (!response.ok) {
      throw new Error("Server error: " + response.status);
    }

    const data = await response.json();

    loading.textContent = data.reply;

    history.push(
      { role: "user", text: message },
      { role: "model", text: data.reply }
    );

  } catch (error) {
    loading.textContent =
      "Connection error! Please check your backend.";
    console.error(error);
  }

  sendBtn.disabled = false;
}

sendBtn.addEventListener("click", sendMessage);

messageInput.addEventListener("keydown", function(e) {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

newChat.addEventListener("click", function() {
  history = [];
  chatBox.innerHTML = `
    <div class="welcome">
      <h1>Hello, I'm VEER AI</h1>
      <p>How can I help you today?</p>
    </div>
  `;
});


