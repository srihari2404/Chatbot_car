from flask import Flask, render_template, request, jsonify
import pandas as pd
import requests
from sentence_transformers import SentenceTransformer, util
from googletrans import Translator

# Load Excel data
df = pd.read_excel("D:/Car/car_issues.xlsx")

# Load sentence transformer model with fallback
try:
    model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
    print("✅ Loaded multilingual model: paraphrase-multilingual-MiniLM-L12-v2")
except Exception as e:
    print(f"⚠️ Could not load multilingual model, falling back. Error: {e}")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    print("✅ Loaded fallback model: all-MiniLM-L6-v2")

# Pre-compute embeddings
problem_embeddings = model.encode(df['Car_Problem'].tolist(), convert_to_tensor=True)

# Setup translator
translator = Translator()

# Initialize Flask
app = Flask(__name__)

# Ollama interaction function
def ask_ollama(prompt):
    try:
        response = requests.post(
            'http://localhost:11434/api/generate',
            json={
                "model": "mistral",
                "prompt": prompt + "\nExplain the root causes clearly with diagnostic steps in 3-4 sentences. Respond like a helpful automotive technician.",
                "stream": False
            }
        )
        return response.json()['response']
    except Exception as e:
        return f"[Ollama error] {str(e)}"

# Translate utility
def translate(text, lang):
    try:
        translated = translator.translate(text, dest=lang)
        return translated.text
    except:
        return text

# Detect language
def detect_lang(text):
    try:
        return translator.detect(text).lang
    except:
        return 'en'

# Semantic match function
def find_best_match(query):
    query_embedding = model.encode(query, convert_to_tensor=True)
    scores = util.pytorch_cos_sim(query_embedding, problem_embeddings)[0]
    best_score = scores.max().item()
    best_idx = scores.argmax().item()
    if best_score >= 0.7:
        return df.iloc[best_idx]['Solution']
    return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_text = request.json['message']

    # Detect and translate to English
    user_lang = detect_lang(user_text)
    text_en = translate(user_text, 'en')

    # Check for solution from Excel
    solution = find_best_match(text_en)
    if solution:
        reply_en = solution
    else:
        reply_en = ask_ollama(f"Automotive issue: {text_en}")

    # Translate back to user language
    reply_user_lang = translate(reply_en, user_lang)

    return jsonify({"reply": reply_user_lang})

if __name__ == '__main__':
    app.run(debug=True)
