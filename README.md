# 🛠️ AI Customer Support Agent with Memory (FastAPI)

This project is a customer support AI assistant built with **FastAPI**, powered by **Groq LLMs** and **Mem0 memory API**. It can respond to customer queries, remember past conversations, and even generate synthetic customer data for testing.

---

## 🚀 Features

- 🔍 Contextual query handling with Groq LLM
- 🧠 Memory storage and retrieval using Mem0
- 🧪 Synthetic data generation for customer profiles
- 📜 REST API endpoints for interaction
- ⚙️ Easy integration with external frontends (e.g., React, Streamlit)

---

## 🧾 Requirements

- Python 3.10+
- FastAPI
- Uvicorn
- Groq Python SDK
- Mem0 Python SDK
- `python-dotenv` for env management

### 📦 Install Dependencies

```bash
pip install -r requirements.txt
```

---

## ⚙️ Setup

1. Clone this repository and navigate to the directory.

2. Create a `.env` file:

```
GROQ_API_KEY=your-groq-api-key
MEM0_API_KEY=your-mem0-api-key
```

3. Add a `company.json` file in the root directory with details about your company (shipping policy, refund info, product catalog, etc.).

4. Run the FastAPI server:

```bash
uvicorn fastAPI:app --reload
```

Server will start at: [http://127.0.0.1:8000](http://127.0.0.1:8000)

---



## 📚 API Endpoints

### 1. 📤 `POST /query`

Ask a customer-related question and get an AI response, including relevant memory context.

#### Request Body:
```json
{
  "query": "Where is my order?",
  "customer_id": "123456"
}
```

#### Response:
```json
{
  "answer": "Your order will be delivered by April 10th."
}
```

---

### 2. 🧬 `GET /generate_synthetic_data/{customer_id}`

Generate and store a realistic, AI-generated customer profile and order history for testing.

#### Example:
```bash
GET /generate_synthetic_data/123456
```

#### Response:
```json
{
  "name": "John Doe",
  "recent_order": {
    "product": "4K Smart TV",
    "order_date": "March 28, 2025",
    "delivery_date": "April 10, 2025"
  },
}
```

---

### 3. 🧠 `GET /get_memories/{customer_id}`

Retrieve all stored interactions/memories for a customer.

#### Example:
```bash
GET /get_memories/123456
```

#### Response:
```json
{
  "results": [
    {
      "memory": "User inquired about a delayed package."
    },
  ]
}
```

---

### 4. 🧼 `DELETE /clear_memory/{customer_id}`

Clear all memory associated with a customer.

#### Example:
```bash
DELETE /clear_memory/123456
```

#### Response:
```json
{
  "message": "Memory cleared successfully."
}
```

---

## 🧪 Example Workflow

```bash
1. GET    /generate_synthetic_data/john_doe_123
2. POST   /query — Ask about orders or refunds
3. GET    /get_memories/john_doe_123 — See the memory trail
4. DELETE /clear_memory/john_doe_123 — Erase everything
```

---

## 🛡️ License

MIT © 2025 Arcai.Engineer

---

## 💬 Questions?

Open an issue or reach out at [arcaiengineer@gmail.com].

---

## ✨ Coming Soon

- Webhook integration
- User auth layer
