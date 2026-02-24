import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_cors import CORS

# Import your RAG system
from optimized_rag import OptimizedOceanRAG   # Save your class in optimized_rag.py

# ---------------- Flask Setup ----------------
app = Flask(__name__)
CORS(app)  # Allow requests from React frontend

# Load dotenv
load_dotenv()

# Initialize RAG system (load once at startup)
rag_system = OptimizedOceanRAG()
if not rag_system.load_system():
    print("❌ Failed to load RAG system")
else:
    print("✅ RAG system loaded successfully")


# ---------------- API Routes ----------------
@app.route('/api/auth/verify', methods=['GET'])
def verify_auth():
    auth_header = request.headers.get('Authorization')
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
        # TODO: actually verify your token here
        if token == "valid-token":  
            return jsonify({"username": "testuser"})
        else:
            return jsonify({"error": "Invalid token"}), 401
    return jsonify({"error": "No token provided"}), 401


@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        query = data.get("message", "").strip()

        if not query:
            return jsonify({"response": "Please enter a valid ocean-related query."})

        # Process query with your fast RAG system
        response = rag_system.fast_query(query)

        return jsonify({"response": response})

    except Exception as e:
        return jsonify({"error": str(e)}), 500
# ---------------- Run Server ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
