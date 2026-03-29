# Architecture Overview

## System Philosophy

This is a **retrieval-grounded AI system**:

- Retrieval is deterministic
- LLM is used only for explanation
- No hallucinated outputs

---

## High-Level Flow

User → Frontend → /api/chat → ChatService → Retrieval → Response

---

## Core Components

### ChatService (Orchestrator)

- Intent detection
- Routing
- Context tracking
- Response assembly

---

### RecommendationService

Pipeline:
1. Parse query
2. Extract filters
3. Filter catalog
4. Rank products

---

### ImageSearchService

Pipeline:
1. Encode image (CLIP)
2. Compute similarity
3. Retrieve top-k matches

---

### Catalog Layer

- Local JSON dataset
- Single source of truth
- Fully deterministic

---

## Intent Routing

- general_chat
- recommendation
- image_search
- refinement
- comparison

Routing is rule-based + context-aware.

---

## Context Handling

Stores:
- last products
- filters
- category
- intent

Enables:
- refinement
- comparison
- continuity

---

## Retrieval Flows

### Text Flow
Query → Filter → Rank → Results

### Image Flow
Image → Embedding → Similarity → Results

---

## Response Structure

```json
{
  "message": "...",
  "response_type": "...",
  "products": [],
  "context": {},
  "meta": {}
}
```

---

## Key Decisions

- Separation of retrieval and generation
- Single-agent architecture
- Controlled catalog
- Lightweight memory

---

## Why This Works

- Easy to debug
- Easy to explain
- Predictable behavior
- Strong system design signal