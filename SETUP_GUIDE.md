# 🚀 Setup Guide - NLP Query Engine

Follow these steps to set up and run the project.

## ✅ Step 1: Install Python (if not installed)

1. Download Python 3.9+ from https://www.python.org/downloads/
2. **IMPORTANT**: Check "Add Python to PATH" during installation
3. Verify installation:
   ```powershell
   python --version
   ```

## ✅ Step 2: Backend Setup

Open PowerShell and navigate to the project:

```powershell
cd "c:\Users\abhic\OneDrive\Desktop\Interships\NPL-Project\backend"
```

### Create Virtual Environment
```powershell
python -m venv venv
```

### Activate Virtual Environment
```powershell
.\venv\Scripts\Activate
```

You should see `(venv)` in your prompt.

### Install Dependencies
```powershell
pip install -r requirements.txt
```

This will take a few minutes to download all packages.

### Seed Demo Database
```powershell
python seed_demo_db.py
```

You should see: ✅ Seeded demo database with 10 employees

### Run Backend Server
```powershell
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Backend is now running at: **http://localhost:8000**

Keep this terminal open!

## ✅ Step 3: Test Backend (Optional)

Open a **NEW** PowerShell window:

```powershell
cd "c:\Users\abhic\OneDrive\Desktop\Interships\NPL-Project\backend"
.\venv\Scripts\Activate
$env:FAST_TEST = "1"
pytest test_api.py -v
```

## ✅ Step 4: Frontend Setup

Open a **NEW** PowerShell window:

```powershell
cd "c:\Users\abhic\OneDrive\Desktop\Interships\NPL-Project\frontend"
```

### Install Node Dependencies
```powershell
npm install
```

This will take a few minutes.

### Start Frontend
```powershell
npm start
```

Frontend will open automatically at: **http://localhost:3000**

## ✅ Step 5: Use the Application

1. **Database Tab**: 
   - Connection string is pre-filled: `sqlite:///./demo_employees.db`
   - Click "Connect & Discover Schema"
   - You'll see the employees table with columns

2. **Documents Tab**:
   - Drag and drop `backend/sample_resume.txt` or browse to upload it
   - Click "Upload"
   - Wait for processing to complete

3. **Query Tab**:
   - Try example queries:
     - "Show all employees hired this year"
     - "Average salary by department"
     - "Find Python developers in Engineering"
     - "Top 3 highest paid employees"
     - "Show resumes mentioning JavaScript"

4. **Metrics Tab**:
   - View performance metrics
   - Click "Refresh" to update

## 🔧 Troubleshooting

### Python not found
- Reinstall Python and check "Add to PATH"
- Or use full path: `C:\Users\abhic\AppData\Local\Programs\Python\Python3XX\python.exe`

### pip not found
- After activating venv, use: `python -m pip install -r requirements.txt`

### Node/npm not found
- Install Node.js from https://nodejs.org/
- Restart PowerShell after installation

### Port already in use
- Backend: Change port in command: `uvicorn main:app --reload --port 8001`
- Frontend: It will prompt you to use a different port

### CORS errors
- Make sure backend is running on port 8000
- Check that frontend is making requests to http://localhost:8000

## 📊 Expected Test Results

When you run the tests, you should see:

```
test_health_endpoint PASSED
test_connect_database_and_discover_schema PASSED
test_get_schema PASSED
test_upload_document PASSED
test_query_employees_hired_this_year PASSED
test_query_average_salary_by_department PASSED
test_query_python_developers_in_engineering PASSED
test_query_top_3_highest_paid PASSED
test_query_resumes_mentioning_javascript PASSED
test_metrics_tracking PASSED

✅ All tests should complete in < 2 seconds each
```

## 🎯 Quick Start Commands

**Terminal 1 - Backend:**
```powershell
cd backend
.\venv\Scripts\Activate
uvicorn main:app --reload
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
npm start
```

**Terminal 3 - Tests (Optional):**
```powershell
cd backend
.\venv\Scripts\Activate
$env:FAST_TEST = "1"
pytest test_api.py -v
```

## 📝 Notes

- First time running may download the sentence-transformer model (~90MB)
- Use `FAST_TEST=1` environment variable to skip model download in tests
- All data is stored locally in SQLite database
- Documents are stored in `backend/storage/documents/`
- Vector index is stored in `backend/storage/faiss/`

## ✨ You're all set!

The application is now running and ready to use. Enjoy querying your data with natural language! 🎉
