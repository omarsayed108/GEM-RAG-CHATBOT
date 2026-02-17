# Grand Egyptian Museum – RAG Chatbot

AI-powered bilingual (English & Arabic) virtual guide for the Grand Egyptian Museum. Built with Cohere embeddings, reranking, FAISS, and Streamlit.

## Features

- **RAG with reranking** – Retrieves and reranks sources for accurate answers  
- **Bilingual** – Automatic language detection; answers in English or Arabic  
- **Sources** – Each answer links to dataset excerpts  
- **Caching** – Repeated questions answered instantly  
- **Analytics** – Session stats and query logging (optional)

## Quick start

### 1. Clone and install

```bash
git clone <your-repo-url>
cd RAG_ENHANCED
pip install -r requirements.txt
```
Replace `<your-repo-url>` with your GitHub repo URL after you create it.

### 2. Environment

Copy the example env file and add your [Cohere API key](https://dashboard.cohere.com/api-keys):

```bash
cp env.example .env
```

Edit `.env`:

```env
COHERE_API_KEY=your_cohere_api_key_here
```

### 3. Dataset

Place `GEM_Comprehensive_Dataset.txt` in the project root (or ensure it’s present if provided separately).

### 4. Run

```bash
streamlit run gem_chatbot_enhanced_app.py
```

Open http://localhost:8501

## Project layout

| File | Description |
|------|-------------|
| `gem_chatbot_enhanced_app.py` | Streamlit web UI |
| `gem_rag_enhanced.py` | RAG logic (retrieval, rerank, cache, analytics) |
| `requirements.txt` | Python dependencies |
| `env.example` | Example environment variables (copy to `.env`) |
| `GEM_Comprehensive_Dataset.txt` | Museum knowledge base |

See [README_ENHANCED.md](README_ENHANCED.md) for detailed docs and [QUICKSTART.md](QUICKSTART.md) for a short setup guide.

## Requirements

- Python 3.9+
- Cohere API key

**Powered by Omar Elsayed**
