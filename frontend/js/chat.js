// Global UI elements
const chatBox = document.getElementById("chat-box");
const userInput = document.getElementById("user-input");
const emotionStatus = document.getElementById("emotion-status");

// Stress Level Elements
const stressIndicator = document.getElementById("stress-indicator");
const stressEmoji = stressIndicator.querySelector(".emoji");
const stressLevelText = stressIndicator.querySelector(".level");

// Crisis Map Elements
const crisisMapModal = document.getElementById("crisis-map-modal");

// Allow pressing Enter to send
userInput.addEventListener("keypress", function (event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});

async function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;

    // 1. Add User Message
    addMessage(text, 'user');
    userInput.value = "";

    // 2. Add Bot "Typing..." placeholder
    // Keeping this hidden for now, but leaving logic intact
    const typingMessage = addMessage("", 'bot');
    typingMessage.classList.add('gemini-cursor');

    // 3. Set Stress UI to thinking
    stressEmoji.innerText = "✨";
    stressLevelText.innerText = "Evaluating...";

    try {
        // 4. Send to Backend
        const response = await fetch("http://127.0.0.1:8000/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ message: text })
        });

        const data = await response.json();

        // 5. Update UI Emotion & Stress Level
        if (data.emotion) {
            updateTheme(data.emotion);
        }

        if (data.stress_level && data.stress_emoji) {
            stressEmoji.innerText = data.stress_emoji;
            stressLevelText.innerText = `Stress Level: ${data.stress_level}`;
        }

        // Trigger Google Maps Emergency UI if flagged
        if (data.is_crisis) {
            showMapModal();
        }

        // 6. Type out the response
        await typewriterEffect(typingMessage, data.response || data.error || "I'm having trouble responding right now.");

    } catch (error) {
        typingMessage.classList.remove('gemini-cursor');
        typingMessage.innerText = "Connection error. Please check if the server is running.";
        stressEmoji.innerText = "⚠️";
        stressLevelText.innerText = "Connection lost.";
    }
}

function addMessage(text, sender) {
    const div = document.createElement("div");
    div.className = `message ${sender}`;
    div.innerText = text;
    chatBox.appendChild(div);
    scrollToBottom();
    return div;
}

// Gemini-style character-by-character typing effect
async function typewriterEffect(element, text) {
    element.innerText = "";

    // Speed varies between 5ms-25ms per char to feel human
    for (let i = 0; i < text.length; i++) {
        element.innerHTML += text.charAt(i) === '\n' ? '<br>' : text.charAt(i);
        scrollToBottom();

        // Make it slightly faster/slower randomly
        const delay = Math.random() * 20 + 5;
        await new Promise(r => setTimeout(r, delay));
    }

    // Remove the blinking cursor once done
    element.classList.remove('gemini-cursor');
    emotionStatus.innerText = "Symphony is listening...";
}

function updateTheme(emotion) {
    const validEmotions = ['calm', 'anxious', 'anxiety', 'sad', 'angry'];
    const safeEmotion = emotion.toLowerCase();

    if (validEmotions.includes(safeEmotion)) {
        document.body.className = `theme-${safeEmotion} chat-page`;
        emotionStatus.innerText = `Feeling: ${emotion}`;
    }
}

function scrollToBottom() {
    chatBox.scrollTop = chatBox.scrollHeight;
}

// ---------------------------------------------------------
// Crisis Map System
// ---------------------------------------------------------
function showMapModal() {
    if (crisisMapModal) {
        crisisMapModal.classList.add('active');
    }
}

function closeMapModal() {
    if (crisisMapModal) {
        crisisMapModal.classList.remove('active');
    }
}

// ---------------------------------------------------------
// Voice Recognition System
// ---------------------------------------------------------
const voiceBtn = document.getElementById("voice-btn");
let recognition = null;
let isRecording = false;

// Check if browser supports the Web Speech API
if ('webkitSpeechRecognition' in window) {
    recognition = new webkitSpeechRecognition();
    recognition.continuous = false; // Stop when they stop speaking
    recognition.interimResults = true; // Show words as they speak
    recognition.lang = 'en-US';

    recognition.onstart = function () {
        isRecording = true;
        voiceBtn.classList.add("recording");
        userInput.placeholder = "Listening...";
    };

    recognition.onresult = function (event) {
        let interimTranscript = '';
        let finalTranscript = '';

        for (let i = event.resultIndex; i < event.results.length; ++i) {
            if (event.results[i].isFinal) {
                finalTranscript += event.results[i][0].transcript;
            } else {
                interimTranscript += event.results[i][0].transcript;
            }
        }

        // Show what they are saying in real time
        if (finalTranscript) {
            userInput.value += finalTranscript;
        } else {
            // Optional: you could display interim results if you wanted live preview
        }
    };

    recognition.onerror = function (event) {
        console.error("Speech recognition error", event.error);
        stopVoice();
    };

    recognition.onend = function () {
        stopVoice();
        // Auto-send if there is text!
        if (userInput.value.trim().length > 0) {
            sendMessage();
        }
    };

} else {
    // Hide or disable the microphone button if the browser doesn't support Voice API
    if (voiceBtn) {
        voiceBtn.style.display = 'none';
        console.warn("Speech Recognition API not supported in this browser.");
    }
}

function toggleVoice() {
    if (!recognition) return;

    if (isRecording) {
        stopVoice();
    } else {
        recognition.start();
    }
}

function stopVoice() {
    if (!recognition) return;
    recognition.stop();
    isRecording = false;
    voiceBtn.classList.remove("recording");
    userInput.placeholder = "Type your message or use voice...";
}