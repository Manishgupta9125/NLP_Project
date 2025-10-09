# 🔍 NLP Query Engine

A production-ready full-stack application that allows users to query databases and documents using natural language.

## 🌟 Features

- **Dynamic Database Connection**: Connect to PostgreSQL, MySQL, or SQLite databases
- **Auto Schema Discovery**: Automatically detect tables, columns, and relationships
- **Document Processing**: Upload and process PDF, DOCX, TXT, CSV files
- **Natural Language Queries**: Ask questions in plain English
- **Intelligent Query Routing**: Automatically routes queries to SQL or document search
- **Vector Search**: Semantic search using sentence transformers and FAISS
- **Performance Metrics**: Real-time tracking of response times and cache hits
- **Modern UI**: Clean React interface with TailwindCSS

## 🏗️ Architecture

### Backend (FastAPI)
- Auto schema discovery with SQLAlchemy
- Document embeddings using `sentence-transformers/all-MiniLM-L6-v2`
- FAISS vector store for semantic search
- Async I/O for high concurrency
- Query caching and performance monitoring

### Frontend (React + TailwindCSS)
- Database connector with schema visualization
- Drag-and-drop document uploader
- Query panel with example queries
- Results view with SQL and document matches
- Metrics dashboard

## 📋 Prerequisites

- Python 3.9+
- Node.js 16+
- npm or yarn

## 🚀 Quick Start

### 1. Backend Setup

```powershell
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Seed demo database
python seed_demo_db.py

# Run backend server
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Backend will be available at: http://localhost:8000

### 2. Frontend Setup

```powershell
# Open new terminal and navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

Frontend will be available at: http://localhost:3000

## 🧪 Running Tests

### Backend Tests

```powershell
cd backend

# Set FAST_TEST mode to avoid heavy model downloads
$env:FAST_TEST="1"

# Run pytest suite
pytest test_api.py -v -s
```

The test suite validates:
- Database connection and schema discovery
- Document upload and processing
- All 5 required test queries:
  1. "Show all employees hired this year"
  2. "Average salary by department"
  3. "Find Python developers in Engineering"
  4. "Top 3 highest paid employees"
  5. "Show resumes mentioning JavaScript"

## 📁 Project Structure

```
NPL-Project/
├── backend/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── ingestion.py      # Database & document ingestion endpoints
│   │   │   ├── query.py          # Query processing endpoint
│   │   │   └── schema.py         # Schema retrieval endpoint
│   │   └── models/
│   │       ├── ingestion_models.py
│   │       └── query_models.py
│   ├── services/
│   │   ├── schema_discovery.py   # Auto schema detection
│   │   ├── document_processor.py # Document parsing & embedding
│   │   └── query_engine.py       # NL query classification & execution
│   ├── main.py                   # FastAPI application
│   ├── app_state.py              # Shared application state
│   ├── config.yml                # Configuration
│   ├── requirements.txt          # Python dependencies
│   ├── seed_demo_db.py           # Demo database seeder
│   ├── sample_resume.txt         # Sample document
│   └── test_api.py               # Automated test suite
│
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── DatabaseConnector.js
    │   │   ├── DocumentUploader.js
    │   │   ├── QueryPanel.js
    │   │   ├── ResultsView.js
    │   │   └── MetricsDashboard.js
    │   ├── App.js
    │   └── index.js
    ├── public/
    ├── package.json
    └── tailwind.config.js
```

## 🔌 API Endpoints

### Ingestion
- `POST /api/ingest/database` - Connect to database and discover schema
- `POST /api/ingest/documents` - Upload documents for processing
- `GET /api/ingest/status` - Check document processing status

### Query
- `POST /api/query` - Process natural language query
- `GET /api/schema` - Retrieve discovered schema

### Health
- `GET /api/health` - Health check and metrics

## 💡 Usage Examples

### Connect to Database
```json
POST /api/ingest/database
{
  "connection_string": "sqlite:///./demo_employees.db"
}
```

### Upload Documents
```bash
POST /api/ingest/documents
Content-Type: multipart/form-data
files: [file1.pdf, file2.docx]
```

### Query
```json
POST /api/query
{
  "query": "Show all employees hired this year",
  "top_k": 5
}
```

## 🎯 Test Queries

Try these queries in the UI:

1. **SQL Queries**:
   - "Show all employees hired this year"
   - "Average salary by department"
   - "Find Python developers in Engineering"
   - "Top 3 highest paid employees"

2. **Document Queries**:
   - "Show resumes mentioning JavaScript"
   - "Find documents about Python"

3. **Hybrid Queries**:
   - "Python developers" (searches both DB and documents)

## ⚙️ Configuration

Edit `backend/config.yml` to customize:

```yaml
app:
  host: 127.0.0.1
  port: 8000

embeddings:
  model_name: sentence-transformers/all-MiniLM-L6-v2

cache:
  backend: in_memory
  ttl_seconds: 600
```

## 🔧 Environment Variables

- `FAST_TEST=1` - Use lightweight hashing encoder instead of downloading transformer models (for testing)

## 📊 Performance

All queries are designed to complete within 2 seconds:
- Schema discovery: < 2s
- Document upload: Background processing
- Query execution: < 2s
- Average response time tracked in metrics

## 🛠️ Technologies

**Backend**:
- FastAPI - Modern async web framework
- SQLAlchemy - Database ORM
- SentenceTransformers - Text embeddings
- FAISS - Vector similarity search
- Pydantic - Data validation
- Uvicorn - ASGI server

**Frontend**:
- React 18 - UI framework
- TailwindCSS - Styling
- Axios - HTTP client
- Lucide React - Icons

## 🐛 Troubleshooting

### Backend won't start
- Ensure Python 3.9+ is installed
- Activate virtual environment
- Install all requirements: `pip install -r requirements.txt`

### Frontend won't start
- Ensure Node.js 16+ is installed
- Delete `node_modules` and run `npm install` again

### CORS errors
- Ensure backend is running on port 8000
- Check CORS middleware in `backend/main.py`

### Model download issues
- Set `FAST_TEST=1` to skip heavy model downloads
- Or ensure stable internet connection for first run

## 📝 License

MIT License - Feel free to use for learning and production!

## 👨‍💻 Author

Built as a demonstration of modern full-stack NLP application development.

