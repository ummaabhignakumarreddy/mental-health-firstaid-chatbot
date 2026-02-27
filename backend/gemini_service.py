from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def load_system_prompt():
    prompt_path = os.path.join(os.path.dirname(__file__), "prompts", "system_prompt.txt")
    with open(prompt_path, "r") as f:
        return f.read()

system_instruction_text = load_system_prompt() + """
CRITICAL REQUIREMENT:
You MUST respond with a valid JSON object. Do not wrap it in markdown block quotes.
The JSON must have exactly four keys: 
1. `message`: Your empathetic response to the user.
2. `emotion`: A single word describing the user's emotional state, restricted to EXACTLY one of these four words: ["calm", "anxious", "sad", "angry"].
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

# Initialize a stateful chat session with the system prompt
chat_session = client.chats.create(
    model="gemini-2.5-flash",
    config=types.GenerateContentConfig(
        system_instruction=system_instruction_text,
        response_mime_type="application/json",
        temperature=0.7,
    )
)

def generate_response(user_message: str):
    response = chat_session.send_message(user_message)
    return response.text