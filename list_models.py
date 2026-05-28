import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv(override=True)
genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))

print('\n--- Available Models for your API Key ---')
try:
    models = genai.list_models()
    for m in models:
        can_generate = 'generateContent' in m.supported_generation_methods
        can_embed = 'embedContent' in m.supported_generation_methods
        print(f"✅ {m.name} | Chat: {can_generate} | Embed: {can_embed}")
except Exception as e:
    print(f"❌ Error fetching models: {e}")
