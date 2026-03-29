# Commerce AI Agent

A production-style AI-powered commerce assistant that enables:

- Conversational interaction
- Text-based product recommendation
- Image-based product search

Built with a strong emphasis on **retrieval grounding, modular architecture, and production-grade reliability**.

---

## 🚀 Capabilities

### Conversational Assistant
- Handles general questions and shopping guidance

### Text-Based Recommendation
- Parses intent (category, price, attributes)
- Deterministic filtering + ranking
- Catalog-grounded results only

### Image-Based Search
- CLIP embeddings
- Vector similarity search
- Returns visually similar catalog items

### Multi-Turn Interaction
- Refinement ("only black ones")
- Comparison ("compare first two")

---

## 🧠 System Overview

User (Text / Image)  
↓  
Frontend (Next.js)  
↓  
POST /api/chat  
↓  
ChatService (Orchestrator)  
├── RecommendationService  
├── ImageSearchService  
↓  
Catalog Retrieval  
↓  
Ranking  
↓  
LLM (Explanation Only)  
↓  
Structured Response  

---

## ⚙️ Tech Stack

- Backend: FastAPI (Python 3.11)
- Frontend: Next.js
- LLM: OpenAI (generation only)
- Image Search: CLIP
- Vector Search: FAISS / NumPy
- Data: Local JSON catalog
- Validation: Pydantic
- Testing: Pytest

---

## 🎯 Key Design Decisions

- Retrieval-first architecture (no hallucinations)
- LLM used only for explanation
- Single-agent system (/api/chat)
- Deterministic filtering + ranking
- Lightweight session context

---

## 🧪 Demo Guide

Try these:

**General Chat**
```
What can you do?
```

**Recommendation**
```
Show me running shoes under $100
```

**Refinement**
```
Only black ones
```

**Comparison**
```
Compare the first two
```

**Image Search**
Upload an image + optional:
```
Find something like this
```

---

## 📦 Project Structure

```
backend/
frontend/
data/
docs/
```

---

## 🛠️ Setup

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

---

## 🔐 Environment Variables

Backend:
```
OPENAI_API_KEY=your_key
```

Frontend:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 📡 API

Main endpoint:

```
POST /api/chat
```

See:
- `/docs`
- `docs/api.md`

---

## ⚖️ Tradeoffs

- Small catalog → faster, reliable demo
- Deterministic retrieval → no hallucination
- CLIP → simple + effective visual search
- No heavy agent frameworks → better control

---

## 🚧 Limitations

- Limited catalog size
- Basic ranking logic
- No personalization

---

## 🔮 Future Work

- Hybrid search (text + image)
- Learning-to-rank
- Larger catalog
- Personalization

---

## 💡 Why This Approach

This system prioritizes:

- **Reliability over novelty**
- **Explainability over black-box behavior**
- **System design clarity over complexity**

The goal is to demonstrate how AI systems can be built with **strong engineering foundations**, not just prompt engineering.

---

## ✅ What This Demonstrates

- System design thinking
- Modular backend architecture
- Retrieval-grounded AI design
- Clean API contracts
- Production-minded tradeoffs