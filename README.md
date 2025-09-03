# 🤖 GeekyAnts Assignment HR ChatBot

> **AI-powered HR assistant using RAG + smart search**

An intelligent chatbot that helps HR teams quickly find employees through natural language queries.  
Built with **FastAPI**, **Streamlit**, and a hybrid **semantic search system**.

---

## 🚀 Getting Started

### Requirements
- Python installed (ideally 3.8 or higher)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <your-repo>
   cd hr-chatbot
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   # On Linux/Mac
   source venv/bin/activate
   # On Windows
   venv\Scripts\activate
   ```

3. **Install the dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the application**

   **Backend (FastAPI)**
   ```bash
   uvicorn app.main:app --reload
   ```

   **Frontend (Streamlit)**
   ```bash
   streamlit run frontend/streamlit_app.py
   ```

5. **Open in browser**
   - Frontend → http://localhost:8501
   - API Docs → http://localhost:8000/docs

---

## 💡 Features

- **Natural Language Queries** → e.g. "Find React developers with 3+ years of experience"
- **Hybrid Search** → TF-IDF similarity + rule-based filters
- **RAG Architecture** → Retrieval-Augmented Generation for contextual answers
- **Interactive UI** → Streamlit chat interface with employee cards

---

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Streamlit     │    │   FastAPI       │    │   Employee      │
│   Frontend      │───▶│   Backend       │───▶│   Database      │
│                 │    │                 │    │   (JSON)        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                       ┌─────────────────┐
                       │   RAG Engine    │
                       │  - TF-IDF       │
                       │  - Query Parser │
                       └─────────────────┘
```

### Components
- **Frontend**: Streamlit chat UI
- **Backend**: FastAPI REST endpoints
- **RAG Engine**: TF-IDF for semantic matching
- **Database**: JSON employee dataset

---

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **Backend**: FastAPI
- **Search**: TF-IDF + cosine similarity (scikit-learn)
- **Data**: JSON employee dataset
- **Language**: Python 3.8+

---

## 📂 Project Structure

```
hr-chatbot/
├── app/
│   ├── main.py          # FastAPI application
│   ├── models.py        # Pydantic data models
│   ├── database.py      # Employee data handling
│   └── rag_engine.py    # RAG implementation
├── data/
│   └── employees.json   # Employee dataset
├── frontend/
│   └── streamlit_app.py # Streamlit UI
├── requirements.txt     # Dependencies
└── README.md            # This file
```

---

## 🎬 Demo
[📹 Click here to view.](https://drive.google.com/file/d/1-27OmVLA_6UmscMmKcaXQNzNBvE8F-s5/view)

### Example queries you can try:

- "Find Python developers with healthcare experience"
- "Who has worked on React + AWS projects?"
- "List employees available with 5+ years of experience"

---

**Ive tried to follow modern industry standard development practices & utilize effective AI tools like Gemini and Chat-GPT. Thanks for reading.**
