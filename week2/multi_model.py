#This code not works as there is cost involved with voice generating model.
import os
import json
import time
import sqlite3
from dotenv import load_dotenv
from openai import OpenAI
import gradio as gr

# =========================
# Setup & Configuration
# =========================

load_dotenv(override=True)

openai_api_key = os.getenv('OPENAI_API_KEY')
if openai_api_key:
    print(f"OpenAI API Key exists and begins {openai_api_key[:8]}")
else:
    raise RuntimeError("OpenAI API Key not set in environment. Please set OPENAI_API_KEY.")

# Models
MODEL = "gpt-4.1-mini"          # supports tool calling
TTS_MODEL = "gpt-4o-mini-tts"    # text-to-speech model

client = OpenAI()

system_message = """
You are a helpful assistant for an Airline called FlightAI.
Give short, courteous answers, no more than 1 sentence.
Always be accurate. If you don't know the answer, say so.
"""

# =========================
# Database Initialization
# =========================

DB = "prices.db"

with sqlite3.connect(DB) as conn:
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS prices (city TEXT PRIMARY KEY, price REAL)')
    conn.commit()

def get_ticket_price(city: str) -> str:
    """Look up ticket price from SQLite."""
    print(f"DATABASE TOOL CALLED: Getting price for {city}", flush=True)
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT price FROM prices WHERE city = ?', (city.lower(),))
        result = cursor.fetchone()
        if result is None:
            return f"No price data available for {city}."
        return f"Ticket price to {city} is ${result[0]:.2f}"

def set_ticket_price(city: str, price: float) -> None:
    """Insert or update ticket price."""
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO prices (city, price) VALUES (?, ?) '
            'ON CONFLICT(city) DO UPDATE SET price = ?',
            (city.lower(), price, price)
        )
        conn.commit()

# Seed some prices
ticket_prices = {"london": 799, "paris": 899, "tokyo": 1420, "sydney": 2999}
for city, price in ticket_prices.items():
    set_ticket_price(city, price)

# =========================
# Tool (Function) Schema
# =========================

price_function = {
    "name": "get_ticket_price",
    "description": "Get the price of a return ticket to the destination city.",
    "parameters": {
        "type": "object",
        "properties": {
            "destination_city": {
                "type": "string",
                "description": "The city that the customer wants to travel to",
            },
        },
        "required": ["destination_city"],
        "additionalProperties": False
    }
}

tools = [{"type": "function", "function": price_function}]

# =========================
# Text-to-Speech helper
# =========================

def talker(message_text: str) -> str:
    """
    Generate speech audio from reply and return a file path
    suitable for gr.Audio playback.
    """
    # Ask the TTS model for MP3 output
    tts_response = client.audio.speech.create(
        model=TTS_MODEL,
        voice="onyx",       # try "alloy" or "coral" if you like
        input=message_text,
    )

    # Save audio to a unique file to avoid browser caching issues
    out_path = f"tts_{int(time.time() * 1000)}.mp3"
    # In the Python SDK, content is raw bytes for speech
    with open(out_path, "wb") as f:
        f.write(tts_response.content)

    return out_path

# =========================
# Tool call handler
# =========================

def handle_tool_calls_and_return_cities(message):
    """
    Process any tool calls from the model's message.
    Return a list of 'tool' role messages to feed back,
    and a list of destination cities found.
    """
    responses = []
    cities = []

    if not getattr(message, "tool_calls", None):
        return responses, cities

    for tool_call in message.tool_calls:
        if tool_call.function.name == "get_ticket_price":
            # tool_call.function.arguments is a JSON string
            arguments = json.loads(tool_call.function.arguments or "{}")
            city = arguments.get("destination_city")
            if city:
                cities.append(city)
                price_details = get_ticket_price(city)
            else:
                price_details = "No destination city provided."

            responses.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": price_details
            })

    return responses, cities

# =========================
# Core Chat logic
# =========================

def chat(history):
    """
    history: list of dicts [{'role': 'user'|'assistant'|'system', 'content': '...'}, ...]
    Returns updated history and an audio filepath for the assistant's reply.
    """
    # Normalize history shape (Gradio already gives role/content, but let's be explicit)
    history = [{"role": h["role"], "content": h["content"]} for h in history]

    messages = [{"role": "system", "content": system_message}] + history

    # Ask the model; keep tools enabled
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=tools,
        temperature=0  # be accurate/concise per system prompt
    )

    # If model wants to call tools, handle until completion
    while response.choices[0].finish_reason == "tool_calls":
        message = response.choices[0].message
        tool_outputs, _ = handle_tool_calls_and_return_cities(message)

        # Append the model's tool call message and our tool outputs
        messages.append({
            "role": message.role,
            "content": message.content,
            "tool_calls": [tc.model_dump() for tc in message.tool_calls]  # preserve tool_calls info
        })
        messages.extend(tool_outputs)

        # Ask again with tools resolved
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            temperature=0
        )

    # Final assistant reply
    reply = response.choices[0].message.content or "I don't know."

    # Update chat history for UI
    history += [{"role": "assistant", "content": reply}]

    # Generate voice for the assistant reply and return filepath
    voice_path = talker(reply)

    return history, voice_path

# =========================
# Gradio UI
# =========================

def put_message_in_chatbot(message, history):
    """Push the user's message into the Chatbot history."""
    return "", history + [{"role": "user", "content": message}]

with gr.Blocks() as ui:
    with gr.Row():
        chatbot = gr.Chatbot(height=500, type="messages")
    with gr.Row():
        audio_output = gr.Audio(autoplay=True)  # will accept filepath
    with gr.Row():
        message = gr.Textbox(label="Chat with our AI Assistant:")

    # Wire up events: submit -> add to history -> run chat -> update UI + audio
    message.submit(put_message_in_chatbot, inputs=[message, chatbot], outputs=[message, chatbot]).then(
        chat, inputs=chatbot, outputs=[chatbot, audio_output]
    )

ui.launch(inbrowser=True, auth=("admin", "admin"))
