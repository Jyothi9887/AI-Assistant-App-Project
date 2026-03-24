// Show selected section
function showSection(sectionId, btnElement) {
  const sections = document.querySelectorAll('.feature-section');
  const buttons = document.querySelectorAll('.nav-btn');

  sections.forEach(section => {
    section.classList.remove('active-section');
  });

  buttons.forEach(btn => {
    btn.classList.remove('active');
  });

  document.getElementById(sectionId).classList.add('active-section');
  btnElement.classList.add('active');
}

// Chat Assistant
async function sendMessage() {
  const input = document.getElementById('chatInput');
  const chatBox = document.getElementById('chatBox');
  const message = input.value.trim();

  if (!message) {
    alert("Please enter a message.");
    return;
  }

  // Add user message
  const userMsg = document.createElement('div');
  userMsg.className = 'message user-msg';
  userMsg.textContent = message;
  chatBox.appendChild(userMsg);

  input.value = '';

  // Scroll down
  chatBox.scrollTop = chatBox.scrollHeight;

  try {
    const response = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message })
    });

    const data = await response.json();

    const aiMsg = document.createElement('div');
    aiMsg.className = 'message ai-msg';
    aiMsg.textContent = data.reply || "No response";
    chatBox.appendChild(aiMsg);

    chatBox.scrollTop = chatBox.scrollHeight;
  } catch (error) {
    const aiMsg = document.createElement('div');
    aiMsg.className = 'message ai-msg';
    aiMsg.textContent = "Error connecting to server.";
    chatBox.appendChild(aiMsg);
  }
}

// Enter key for chat
document.addEventListener('DOMContentLoaded', () => {
  const chatInput = document.getElementById('chatInput');
  chatInput.addEventListener('keypress', function(event) {
    if (event.key === 'Enter') {
      sendMessage();
    }
  });
});

// Image Generator
async function generateImage() {
  const prompt = document.getElementById('imagePrompt').value.trim();
  const imageResult = document.getElementById('imageResult');

  if (!prompt) {
    alert("Please enter an image prompt.");
    return;
  }

  imageResult.innerHTML = "<p class='placeholder-text'>Generating image...</p>";

  try {
    const response = await fetch('/generate-image', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ prompt })
    });

    const data = await response.json();

    if (data.image_url) {
      imageResult.innerHTML = `<img src="${data.image_url}" alt="Generated Image">`;
    } else {
      imageResult.innerHTML = `<p class='placeholder-text'>${data.error || "Image generation failed."}</p>`;
    }
  } catch (error) {
    imageResult.innerHTML = "<p class='placeholder-text'>Server error while generating image.</p>";
  }
}

// Translator
async function translateText() {
  const text = document.getElementById('translateInput').value.trim();
  const targetLang = document.getElementById('targetLang').value;
  const output = document.getElementById('translationOutput');

  if (!text) {
    alert("Please enter text to translate.");
    return;
  }

  output.textContent = "Translating...";

  try {
    const response = await fetch('/translate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, target_lang: targetLang })
    });

    const data = await response.json();

    if (data.translated_text) {
      output.textContent = data.translated_text;
    } else {
      output.textContent = data.error || "Translation failed.";
    }
  } catch (error) {
    output.textContent = "Server error while translating.";
  }
}