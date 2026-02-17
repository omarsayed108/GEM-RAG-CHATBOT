# ⚡ Quick Start Guide - Enhanced GEM Chatbot

## 5-Minute Setup

### Step 1: Get Your Files Ready (1 min)
```bash
# You should have these files:
├── gem_rag_enhanced.py
├── gem_chatbot_enhanced_app.py
├── requirements.txt
├── GEM_Comprehensive_Dataset.txt
└── .env (you'll create this)
```

### Step 2: Install Dependencies (2 min)
```bash
pip install -r requirements.txt
```

### Step 3: Set Up API Key (1 min)
1. Get Cohere API key: https://cohere.com (free tier available)
2. Create `.env` file:
```env
COHERE_API_KEY=your_actual_key_here
```

### Step 4: Run! (1 min)
```bash
streamlit run gem_chatbot_enhanced_app.py
```

🎉 **Done!** Your chatbot is running at `http://localhost:8501`

---

## First 3 Questions to Try

### English:
1. "What are the opening hours?"
2. "How much are tickets for students?"
3. "Can I take photos inside?"

### Arabic:
1. "ما هي مواعيد العمل؟"
2. "كم سعر التذكرة؟"
3. "هل يوجد واي فاي؟"

---

## Understanding Your Dashboard

### Left Sidebar (3 Tabs):

**Tab 1 - Examples**
- Click pre-loaded questions (English & Arabic)
- Quick way to explore

**Tab 2 - Analytics**
- Session statistics
- Language distribution
- Popular topics

**Tab 3 - Settings**
- Clear chat / Clear cache
- Technical details (chunks, cache size)

### Main Chat Area:
- Type your question
- See streamed response
- Click "📚 X sources" for excerpts
- Give feedback with 👍/👎

---

## What Makes This "Enhanced"?

1. **Better Answers (Reranking)** – Retrieves 8 docs, keeps best 5 with Cohere rerank  
2. **Bilingual** – Auto-detects English/Arabic and responds in same language  
3. **Caching** – Repeated queries answered instantly  
4. **Analytics** – Session stats and optional JSONL logging  

---

## Troubleshooting

### "COHERE_API_KEY is required"
Create `.env` with: `COHERE_API_KEY=your_key_here`

### "Dataset not found"
Ensure `GEM_Comprehensive_Dataset.txt` is in the project directory.

### App won't start
```bash
pip install --upgrade -r requirements.txt
streamlit --version  # Should be 1.41+
```

---

See **README_ENHANCED.md** for full documentation.

**Powered by Omar Elsayed**
