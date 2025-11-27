import os
from dotenv import load_dotenv
from google import genai
from openai import OpenAI

load_dotenv(override=True)

client = genai.Client()
openai = OpenAI()

response = client.models.generate_content(
    model="gemini-2.5-flash-lite", contents="Describe the color Blue to someone who's never been able to see in 1 sentence"
)
print("Response by Google Gemini model gemini-2.5-flash-lite")
print(response.text)

response = openai.chat.completions.create(
    model="gpt-4.1-mini", messages=[{"role": "user", "content": "Describe the color Blue to someone who's never been able to see in 1 sentence"}]
)
print("Response by OpenAI model gpt-4.1-mini")
print(response.choices[0].message.content)