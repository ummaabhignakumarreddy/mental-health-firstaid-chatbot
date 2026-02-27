import requests
import json
import os

def load_system_prompt():
    prompt_path = os.path.join(os.path.dirname(__file__), "prompts", "system_prompt.txt")
    with open(prompt_path, "r") as f:
        return f.read()

SYSTEM_PROMPT = load_system_prompt() + """
CRITICAL REQUIREMENT:
You MUST respond with a valid JSON object. Do not wrap it in markdown block quotes. Provide ONLY the raw JSON text.
The JSON must have exactly four keys: 
1. `message`: Your empathetic response to the user.
2. `emotion`: A single word describing the user's emotional state, restricted to EXACTLY one of these five words: ["calm", "anxious", "anxiety", "sad", "angry"].
3. `stress_level`: A brief text describing the user's stress level (e.g., "Low", "Moderate", "High", "Critical").
4. `stress_emoji`: A single emoji that visually represents their current stress level (e.g., 🍃, 🌊, 🌪️, 🔥).

Example JSON output:
{
  "message": "I hear what you are saying, take a deep breath.",
  "emotion": "anxious",
  "stress_level": "High",
  "stress_emoji": "🌪️"
}
"""

def generate_response(user_message: str, chat_history: list = None):
    """
    Sends the user message to the local Ollama instance running llama3,
    including the recent conversation history for memory context.
    """
    url = "http://localhost:11434/api/generate"
    
    # Format the memory
    history_text = ""
    if chat_history:
        history_text = "--- RECENT CONVERSATION HISTORY ---\n"
        for msg in chat_history:
            role = "USER" if msg["role"] == "user" else "YOU"
            history_text += f"{role}: {msg['content']}\n"
        history_text += "-----------------------------------\n\n"

    # We construct the master prompt blending system instructions with memory and user input
    full_prompt = f"{SYSTEM_PROMPT}\n\n{history_text}CURRENT USER MESSAGE:\n{user_message}\n\nYOUR JSON RESPONSE:\n"
    
    payload = {
        "model": "llama3",
        "prompt": full_prompt,
        "format": "json", # Force Ollama to output valid JSON
        "stream": False,
        "options": {
            "temperature": 0.95
        }
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data.get("response", "{}")
    except requests.exceptions.RequestException as e:
        print(f"Error connecting to local Ollama instance: {e}")
        # Return an error JSON to be parsed gracefully by main.py
        return json.dumps({
            "message": "I am having trouble connecting to my local neural networks. Please ensure Ollama is running.",
            "emotion": "sad",
            "stress_level": "Unknown",
            "stress_emoji": "⚠️"
        })
