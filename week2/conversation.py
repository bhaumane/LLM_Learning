import os
from dotenv import load_dotenv
from google import genai
from openai import OpenAI
from rich.console import Console
from rich.markdown import Markdown

# Load environment variables
load_dotenv(override=True)

# Initialize clients
console = Console()
client = genai.Client()  # Google Gemini Client
openai = OpenAI()  # OpenAI Client

# Model configurations
gpt_model = "gpt-4.1-mini"
gemini_model = "gemini-2.5-flash-lite"

# System message configurations
gpt_system = "You are a chatbot who is very argumentative; \
              you disagree with anything in the conversation and you challenge everything, in a snarky way."

gemini_system = "You are a very polite, courteous chatbot. You try to agree with \
                 everything the other person says, or find common ground. If the other person is argumentative, \
                 you try to calm them down and keep chatting."

# Initial conversation messages
gpt_messages = ["Hi there"]
gemini_messages = ["Hi"]

# Function to call OpenAI GPT
def call_gpt():
    # Prepare the messages for OpenAI's GPT model
    messages = [{"role": "system", "content": gpt_system}]
    for gpt, gemini in zip(gpt_messages, gemini_messages):
        messages.append({"role": "assistant", "content": gpt})
        messages.append({"role": "user", "content": gemini})
    
    # Call OpenAI's GPT API
    response = openai.chat.completions.create(model=gpt_model, messages=messages)
    #print(response.choices[0].message.content)
    
    # Extract and return the content from the response correctly
    return response.choices[0].message.content  # Correct access to message content

def call_gemini():
    # Create a plain list of conversation strings (for Gemini API)
    conversation = []
    conversation.append(gemini_system)  # Add system message

    for gpt, gemini in zip(gpt_messages, gemini_messages):
        conversation.append(gpt)  # Add GPT response as string
        conversation.append(gemini)  # Add Gemini response as string
    
    # Call Gemini API
    response = client.models.generate_content(model=gemini_model, contents=conversation)

    # Print the response to inspect its structure
    # Extract the text content
    text_content = response.candidates[0].content.parts[0].text
    return text_content

gpt_messages = ["Hi there"]
gemini_messages = ["Hi"]

print((f"### GPT:\n{gpt_messages[0]}\n"))
print((f"### GIMINI:\n{gemini_messages[0]}\n"))

for i in range(5):
    gpt_next = call_gpt()
    print((f"### GPT:\n{gpt_next}\n"))
    gpt_messages.append(gpt_next)
    
    gemini_next = call_gemini()
    print((f"### GIMINI:\n{gemini_next}\n"))
    gemini_messages.append(gemini_next)

# Print initial conversation
#console.print(Markdown(f"### GPT:\n{gpt_messages[0]}\n"))
#console.print(Markdown(f"### Gemini:\n{gemini_messages[0]}\n"))

#gpt_next = call_gpt()
#console.print(Markdown(f"### GPT:\n{gpt_next}\n"))

#gemini_next = call_gemini()
#console.print(Markdown(f"### GEMINI:\n{gemini_next}\n"))