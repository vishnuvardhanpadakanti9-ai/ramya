# 🌾 KrishiSahay – Generative AI Agricultural Query Resolution System

> **AI-powered assistant helping Indian farmers with crop management, pest control, fertilizers, and government schemes.**

Built with **FastAPI + FAISS + IBM watsonx.ai** | Supports 9 Indian languages | Offline-capable

---

## 📁 Project Structure

```
KrishiSahay/
├── app/
│   ├── __init__.py          # Package init
│   ├── main.py              # FastAPI app + API routes
│   ├── query_engine.py      # RAG pipeline (FAISS + IBM AI)
│   ├── knowledge_base.py    # Agricultural knowledge data
│   ├── ibm_client.py        # IBM watsonx.ai client
│   ├── language_handler.py  # Multilingual support (9 languages)
│   └── offline_cache.py     # SQLite offline cache
├── static/
│   ├── css/style.css        # UI styling
│   └── js/app.js            # Frontend JavaScript
├── templates/
│   └── index.html           # Web interface
├── scripts/
│   └── build_index.py       # FAISS index builder
├── data/                    # (optional) Extra JSON knowledge files
├── models/                  # Auto-generated FAISS index files
├── .env.example             # Environment variables template
├── requirements.txt         # Python dependencies
├── run.py                   # Application entry point
└── README.md
```

---

## ⚙️ Setup & Run in VS Code

### Step 1 – Prerequisites
```bash
# Ensure Python 3.9+ is installed
python --version

# Ensure pip is up to date
pip install --upgrade pip
```

### Step 2 – Clone / Open project in VS Code
```bash
# Open the project folder
cd KrishiSahay
code .
```

### Step 3 – Create virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### Step 4 – Install dependencies
```bash
pip install -r requirements.txt
```

> **Note:** If `faiss-cpu` fails on Mac M1/M2:
> ```bash
> conda install -c conda-forge faiss-cpu
> ```

### Step 5 – Configure environment (optional)
```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your IBM credentials (optional)
# Without IBM credentials, the local fallback engine is used automatically
```

### Step 6 – Build FAISS index (optional but recommended)
```bash
python scripts/build_index.py
```

### Step 7 – Run the application
```bash
python run.py
```

### Step 8 – Open in browser
```
http://localhost:8000
```

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Web UI |
| POST | `/query` | Main query endpoint |
| GET | `/health` | Health check |
| GET | `/languages` | Supported languages |
| GET | `/categories` | Query categories |
| GET | `/docs` | Swagger API docs |

### Example API Request:
```bash
curl -X POST "http://localhost:8000/query" \
     -H "Content-Type: application/json" \
     -d '{
       "query": "How to control stem borer in rice?",
       "language": "en",
       "farmer_location": "Warangal, Telangana",
       "crop_type": "Rice"
     }'
```

---

## 🤖 IBM watsonx.ai Setup (Optional)

1. Create a free account at [cloud.ibm.com](https://cloud.ibm.com)
2. Create a Watson Studio project
3. Get your API key from IAM → API Keys
4. Add to `.env`:
   ```
   IBM_API_KEY=your_key_here
   IBM_PROJECT_ID=your_project_id
   IBM_REGION=us-south
   ```

> **Without IBM credentials**, the system uses the built-in local fallback engine which provides quality answers for all major agricultural topics.

---

## 🌍 Supported Languages

| Code | Language | Code | Language |
|------|----------|------|----------|
| en | English | kn | Kannada |
| hi | Hindi | mr | Marathi |
| te | Telugu | gu | Gujarati |
| ta | Tamil | pa | Punjabi |
| bn | Bengali | | |

---

## 📚 Knowledge Base Categories

- 🌾 Crop Management (Rice, Wheat, Cotton, Maize, Tomato)
- 🐛 Pest Control & IPM
- 🧪 Fertilizers & Soil Nutrients
- 🏛️ Government Schemes (PM-KISAN, PMFBY, KCC, PMKSY)
- 💧 Irrigation & Water Management
- 🪴 Soil Health
- 📅 Weather & Season Advisory

---

## 🛠️ Technologies Used

| Technology | Purpose |
|-----------|---------|
| FastAPI | REST API framework |
| FAISS | Vector similarity search |
| Sentence Transformers | Text embeddings (all-MiniLM-L6-v2) |
| IBM watsonx.ai | Generative AI response |
| SQLite | Offline caching |
| googletrans | Multilingual translation |
| Python 3.9+ | Core language |

---

## 📞 Farmer Helplines

- **Kisan Call Centre**: 1800-180-1551 (Free, multilingual)
- **PM-KISAN Helpline**: 155261
- **Crop Insurance**: 14447
- **Kisan Suvidha App**: Available on Google Play Store

---

## 📄 License
MIT License – Free to use and modify for agricultural welfare projects.
