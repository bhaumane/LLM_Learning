import os
from dotenv import load_dotenv
from openai import OpenAI
import gradio as gr 

load_dotenv(override=True)
openai_api_key = os.getenv('OPENAI_API_KEY')
#google_api_key = os.getenv('GEMINI_API_KEY')
openai = OpenAI()

#gemini_url = "https://generativelanguage.googleapis.com/v1beta/openai/"

#gemini = OpenAI(api_key=google_api_key, base_url=gemini_url)


system_message = "You are a helpful assistant that responds in markdown without code blocks"

def message_gpt(prompt):
    messages = [{"role": "system", "content": system_message}, {"role": "user", "content": prompt}]
    response = openai.chat.completions.create(model="gpt-4.1-mini", messages=messages)
    return response.choices[0].message.content



def stream_gpt(prompt):
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": prompt}
      ]
    stream = openai.chat.completions.create(
        model='gpt-4.1-mini',
        messages=messages,
        stream=True
    )
    result = ""
    for chunk in stream:
        result += chunk.choices[0].delta.content or ""
        yield result


message_input = gr.Textbox(label="Your message:", info="Enter a message for GPT-4.1-mini", lines=7)
message_output = gr.Markdown(label="Response:")

view = gr.Interface(
    fn=stream_gpt,
    title="GPT", 
    inputs=[message_input], 
    outputs=[message_output], 
    examples=[
        "Explain the Transformer architecture to a layperson",
        "Explain the Transformer architecture to an aspiring AI engineer",
        ], 
    flagging_mode="never"
    )
view.launch(inbrowser=True)