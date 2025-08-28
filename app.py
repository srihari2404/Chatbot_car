import os
import pandas as pd
from flask import Flask, request, jsonify
from sentence_transformers import SentenceTransformer, util

# ----------------------------
# 1. Load Car Issues Dataset
# ----------------------------
file_path = "D:/Project_car/car_issues.xlsx"

def load_data(file_path):
    try:
        if file_path.endswith(".xlsx"):
            return pd.read_excel(file_path, engine="openpyxl")
        elif file_path.endswith(".xls"):
            return pd.read_excel(file_path, engine="xlrd")
        elif file_path.endswith(".csv"):
            return pd.read_csv(file_path)
        else:
            raise ValueError("Unsupported file format. Use .xlsx, .xls, or .csv")
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return pd.DataFrame(columns=["Problem", "Solution"])  # empty safe fallback

data = load_data(file_path)

# Validate dataset
if "Problem" not in data.columns or "Solution" not in data.columns:
    raise ValueError("❌ Dataset must have 'Problem' and 'Solution' columns!")

# ----------------------------
# 2. Load Sentence Transformer
# ----------------------------
model = SentenceTransformer("all-MiniLM-L6-v2")
problem_embeddings = model.encode(data["Problem"].tolist(), convert_to_tensor=True)

# ----------------------------
# 3. Flask API Setup
# ----------------------------
app = Flask(__name__)

def enhance_answer(base_solution, problem):
    """
    Make the bot sound like a senior technician
    with deeper layered diagnostic style.
    """
    return (
        f"🔧 Based on the reported issue: **{problem}**\n\n"
        f"Here’s a structured diagnostic path you should follow:\n\n"
        f"1️⃣ **Primary Check** – {base_solution}\n\n"
        f"2️⃣ **Secondary Systems** – Inspect related components that may fail under stress "
        f"(heat-sensitive electronics, fuel delivery variations, or hidden vacuum leaks).\n\n"
        f"3️⃣ **Sensor Integrity** – Perform live data analysis using OBD-II scanner to verify "
        f"MAF, O2 sensors, crank/cam sensors for erratic heat-induced signals.\n\n"
        f"4️⃣ **Environmental Factors** – Consider humidity, fuel quality, and altitude-related "
        f"effects that could trigger intermittent faults.\n\n"
        f"5️⃣ **Final Escalation** – If unresolved, conduct an advanced ECU reflash/diagnostic session "
        f"to capture freeze-frame data during misfire events.\n\n"
        f"⚙️ This layered approach prevents oversight of rare, cascading failures that "
        f"even senior technicians might initially miss."
    )

@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("query", "")

    # Encode user query
    query_embedding = model.encode(user_input, convert_to_tensor=True)

    # Find best match
    scores = util.cos_sim(query_embedding, problem_embeddings)[0]
    best_idx = int(scores.argmax())
    best_problem = data.iloc[best_idx]["Problem"]
    best_solution = data.iloc[best_idx]["Solution"]

    # Enhance the solution
    deep_response = enhance_answer(best_solution, best_problem)

    return jsonify({"response": deep_response})

# ----------------------------
# 4. Run App
# ----------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
