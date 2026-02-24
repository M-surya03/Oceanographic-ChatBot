# 🌊 Oceanography Intelligent Chatbot using RAG

## 📌 Project Overview
The **Oceanography Intelligent Chatbot** is a full-stack, domain-specific AI chatbot designed to answer queries related to **oceanography**, with special emphasis on **ARGO floats and ocean data analysis**.  
The system uses **Retrieval-Augmented Generation (RAG)** to provide accurate, context-aware responses by combining vector similarity search with Large Language Models (LLMs).

This project consists of:
- **Backend**: Python-based RAG engine (PostgreSQL + FAISS)
- **Frontend**: JavaScript-based UI started using `npm run dev`

---

## 🎯 Objectives
- Provide accurate answers to oceanography-related questions
- Explain ARGO float data and its role in climate studies
- Reduce hallucinations using RAG architecture
- Enable fast semantic search using FAISS
- Build a clean frontend for user interaction

---

## 🌍 About ARGO Floats
ARGO floats are autonomous robotic instruments deployed globally to measure:
- Ocean temperature
- Salinity
- Pressure (depth)

They are critical for:
- Climate change monitoring
- Ocean circulation analysis
- Weather prediction models

This chatbot is trained to retrieve and explain ARGO float–related knowledge effectively.

---

## 🧠 System Architecture
1. Oceanography & ARGO documents are collected
2. Data is stored/managed using PostgreSQL
3. `ingestion.py` converts documents into embeddings
4. FAISS stores embeddings for fast similarity search
5. `retrieval.py` fetches relevant context
6. Optimized RAG pipeline generates final answers
7. Frontend displays responses to users

---

## 📁 Project Structure
```
MY-PROJECT(SIH - final)
│
├── backend/
│   ├── ingestion.py
│   ├── retrieval.py
│   ├── optimized_rag.py
│   ├── app.py
│   ├── requirements.txt
│
├── frontend/
│   ├── package.json
│   ├── src/
│   └── public/
│
└── README.md
```

---

## ⚙️ Technologies Used
### Backend
- Python 3.10+
- PostgreSQL
- FAISS
- LangChain
- RAG Architecture
- Sentence Embeddings

### Frontend
- Node.js
- npm
- JavaScript
- HTML & CSS

---

## ▶️ How to Run the Project

### 1️⃣ Backend Setup (Python – RAG)
```bash
cd backend
pip install -r requirements.txt
python ingestion.py   # run once
python app.py
```

Backend will start on a local server (example: http://localhost:5000)

---

### 2️⃣ Frontend Setup (Node.js)
```bash
cd frontend
npm install   # run once
npm run dev
```

Frontend will start on a local URL shown in the terminal (example: http://localhost:5173)

---

## 🔗 Frontend–Backend Flow
1. User enters a query in the frontend UI
2. Frontend sends request to backend API
3. Backend retrieves relevant context using FAISS
4. RAG engine generates an accurate response
5. Response is displayed in the frontend

---

## 💡 Example Queries
- What are ARGO floats?
- How does ARGO data help climate monitoring?
- Explain ocean salinity variation
- Role of ocean temperature in global warming

---

## 🚀 Features
- Full-stack AI chatbot
- Domain-specific oceanography knowledge
- Optimized RAG pipeline
- Fast semantic search with FAISS
- Clean frontend interface

---

## 📈 Future Enhancements
- Live ARGO data integration
- Interactive data visualizations
- Web deployment
- Multi-language support

---


