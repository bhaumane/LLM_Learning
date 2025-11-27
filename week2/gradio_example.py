import os
from dotenv import load_dotenv
from openai import OpenAI
import gradio as gr 

load_dotenv(override=True)
openai_api_key = os.getenv('OPENAI_API_KEY')
google_api_key = os.getenv('GEMINI_API_KEY')

if openai_api_key:
    print(f"OpenAI API Key exists and begins {openai_api_key[:8]}")
else:
    print("OpenAI API Key not set")
    
if google_api_key:
    print(f"Google API Key exists and begins {google_api_key[:8]}")
else:
    print("Google API Key not set")

openai = OpenAI()

gemini_url = "https://generativelanguage.googleapis.com/v1beta/openai/"

gemini = OpenAI(api_key=google_api_key, base_url=gemini_url)


system_message = "You are a helpful assistant"

def message_gpt(prompt):
    messages = [{"role": "system", "content": system_message}, {"role": "user", "content": prompt}]
    response = openai.chat.completions.create(model="gpt-4.1-mini", messages=messages)
    return response.choices[0].message.content

output_message = message_gpt("What is today's date?")
print(output_message)

def shout(text):
    print(f"Shout has been called with input {text}")
    return text.upper()

shout("hello")


## Forcing dark mode
"""
Gradio appears in light mode or dark mode depending on the settings of the browser and computer. 
There is a way to force gradio to appear in dark mode, but Gradio recommends against this as 
it should be a user preference (particularly for accessibility reasons). 
But if you wish to force dark mode for your screens, below is how to do it.
"""

force_dark_mode = """
function refresh() {
    const url = new URL(window.location);
    if (url.searchParams.get('__theme') !== 'dark') {
        url.searchParams.set('__theme', 'dark');
        window.location.href = url.href;
    }
}
"""

# Adding inbrowser=True opens up a new browser window automatically
gr.Interface(fn=shout, inputs="textbox", outputs="textbox", flagging_mode="never", js=force_dark_mode).launch(inbrowser=True)