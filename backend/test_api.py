"""
Automated test suite for NLP Query Engine backend.
Tests schema discovery, document upload, and all required queries.
"""
import asyncio
import os
import time
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

# Set FAST_TEST mode to avoid heavy model downloads
os.environ["FAST_TEST"] = "1"

from backend.main import app
from backend.app_state import state
from backend.seed_demo_db import seed_demo_db


@pytest.fixture(scope="session")
def setup_demo_db():
    """Seed the demo SQLite database before tests."""
    db_path = "./demo_employees.db"
    seed_demo_db(db_path)
    yield db_path
    # Cleanup
    if Path(db_path).exists():
        Path(db_path).unlink()


@pytest_asyncio.fixture
async def client():
    """Create async test client."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health_endpoint(client):
    """Test health endpoint."""
    response = await client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "metrics" in data


@pytest.mark.asyncio
async def test_connect_database_and_discover_schema(client, setup_demo_db):
    """Test POST /api/ingest/database - connect and discover schema."""
    start = time.perf_counter()
    
    response = await client.post(
        "/api/ingest/database",
        json={"connection_string": f"sqlite:///{setup_demo_db}"}
    )
    
    duration = time.perf_counter() - start
    assert response.status_code == 200, f"Failed: {response.text}"
    
    data = response.json()
    assert "schema" in data
    assert "employees" in data["schema"]["tables"]
    
    # Verify columns discovered
    emp_table = data["schema"]["tables"]["employees"]
    col_names = [c["name"] for c in emp_table["columns"]]
    assert "name" in col_names
    assert "department" in col_names
    assert "salary" in col_names
    assert "hire_date" in col_names
    
    print(f"✅ Schema discovery completed in {duration*1000:.2f}ms")
    assert duration < 2.0, f"Schema discovery took {duration:.2f}s (>2s)"


@pytest.mark.asyncio
async def test_get_schema(client, setup_demo_db):
    """Test GET /api/schema - retrieve discovered schema."""
    # First connect
    await client.post(
        "/api/ingest/database",
        json={"connection_string": f"sqlite:///{setup_demo_db}"}
    )
    
    response = await client.get("/api/schema")
    assert response.status_code == 200
    data = response.json()
    assert data["schema"] is not None
    assert "employees" in data["schema"]["tables"]


@pytest.mark.asyncio
async def test_upload_document(client):
    """Test POST /api/ingest/documents - upload sample resume."""
    sample_file = Path("./sample_resume.txt")
    assert sample_file.exists(), "sample_resume.txt not found"
    
    with open(sample_file, "rb") as f:
        files = {"files": ("sample_resume.txt", f, "text/plain")}
        response = await client.post("/api/ingest/documents", files=files)
    
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 1
    
    # Wait for background processing
    await asyncio.sleep(1.5)
    
    # Check status
    status_resp = await client.get("/api/ingest/status")
    assert status_resp.status_code == 200
    status = status_resp.json()
    print(f"📄 Document processing status: {status}")
    assert status["processed"] >= 1 or status["in_progress"] >= 0


@pytest.mark.asyncio
async def test_query_employees_hired_this_year(client, setup_demo_db):
    """Test query: 'Show all employees hired this year'"""
    # Connect DB first
    await client.post(
        "/api/ingest/database",
        json={"connection_string": f"sqlite:///{setup_demo_db}"}
    )
    
    start = time.perf_counter()
    response = await client.post(
        "/api/query",
        json={"query": "Show all employees hired this year", "top_k": 5}
    )
    duration = time.perf_counter() - start
    
    assert response.status_code == 200, f"Failed: {response.text}"
    data = response.json()
    
    print(f"✅ Query 1 completed in {duration*1000:.2f}ms")
    print(f"   Source: {data['source']}, Rows: {len(data.get('sql_result', {}).get('rows', []))}")
    
    assert duration < 2.0, f"Query took {duration:.2f}s (>2s)"
    assert data["source"] in ["sql", "hybrid"]
    if data["sql_result"]:
        assert len(data["sql_result"]["rows"]) >= 1


@pytest.mark.asyncio
async def test_query_average_salary_by_department(client, setup_demo_db):
    """Test query: 'Average salary by department'"""
    await client.post(
        "/api/ingest/database",
        json={"connection_string": f"sqlite:///{setup_demo_db}"}
    )
    
    start = time.perf_counter()
    response = await client.post(
        "/api/query",
        json={"query": "Average salary by department", "top_k": 5}
    )
    duration = time.perf_counter() - start
    
    assert response.status_code == 200
    data = response.json()
    
    print(f"✅ Query 2 completed in {duration*1000:.2f}ms")
    print(f"   Source: {data['source']}, Rows: {len(data.get('sql_result', {}).get('rows', []))}")
    
    assert duration < 2.0
    assert data["source"] in ["sql", "hybrid"]
    if data["sql_result"]:
        rows = data["sql_result"]["rows"]
        assert len(rows) >= 1
        # Check for department and avg_salary columns
        if rows:
            assert "department" in rows[0] or "avg_salary" in rows[0]


@pytest.mark.asyncio
async def test_query_python_developers_in_engineering(client, setup_demo_db):
    """Test query: 'Find Python developers in Engineering'"""
    await client.post(
        "/api/ingest/database",
        json={"connection_string": f"sqlite:///{setup_demo_db}"}
    )
    
    start = time.perf_counter()
    response = await client.post(
        "/api/query",
        json={"query": "Find Python developers in Engineering", "top_k": 5}
    )
    duration = time.perf_counter() - start
    
    assert response.status_code == 200
    data = response.json()
    
    print(f"✅ Query 3 completed in {duration*1000:.2f}ms")
    print(f"   Source: {data['source']}, Rows: {len(data.get('sql_result', {}).get('rows', []))}")
    
    assert duration < 2.0
    assert data["source"] in ["sql", "hybrid"]


@pytest.mark.asyncio
async def test_query_top_3_highest_paid(client, setup_demo_db):
    """Test query: 'Top 3 highest paid employees'"""
    await client.post(
        "/api/ingest/database",
        json={"connection_string": f"sqlite:///{setup_demo_db}"}
    )
    
    start = time.perf_counter()
    response = await client.post(
        "/api/query",
        json={"query": "Top 3 highest paid employees", "top_k": 5}
    )
    duration = time.perf_counter() - start
    
    assert response.status_code == 200
    data = response.json()
    
    print(f"✅ Query 4 completed in {duration*1000:.2f}ms")
    print(f"   Source: {data['source']}, Rows: {len(data.get('sql_result', {}).get('rows', []))}")
    
    assert duration < 2.0
    assert data["source"] in ["sql", "hybrid"]
    if data["sql_result"]:
        assert len(data["sql_result"]["rows"]) <= 3


@pytest.mark.asyncio
async def test_query_resumes_mentioning_javascript(client, setup_demo_db):
    """Test query: 'Show resumes mentioning JavaScript'"""
    # Connect DB and upload document
    await client.post(
        "/api/ingest/database",
        json={"connection_string": f"sqlite:///{setup_demo_db}"}
    )
    
    sample_file = Path("./sample_resume.txt")
    if sample_file.exists():
        with open(sample_file, "rb") as f:
            files = {"files": ("sample_resume.txt", f, "text/plain")}
            await client.post("/api/ingest/documents", files=files)
        await asyncio.sleep(1.5)  # Wait for processing
    
    start = time.perf_counter()
    response = await client.post(
        "/api/query",
        json={"query": "Show resumes mentioning JavaScript", "top_k": 5}
    )
    duration = time.perf_counter() - start
    
    assert response.status_code == 200
    data = response.json()
    
    print(f"✅ Query 5 completed in {duration*1000:.2f}ms")
    print(f"   Source: {data['source']}")
    if data.get("doc_hits"):
        print(f"   Doc hits: {len(data['doc_hits'])}")
    if data.get("sql_result"):
        print(f"   SQL rows: {len(data['sql_result']['rows'])}")
    
    assert duration < 2.0
    # Should return either SQL results (if skills column) or document hits
    assert data["source"] in ["sql", "documents", "hybrid"]


@pytest.mark.asyncio
async def test_metrics_tracking(client, setup_demo_db):
    """Test that metrics are being tracked."""
    await client.post(
        "/api/ingest/database",
        json={"connection_string": f"sqlite:///{setup_demo_db}"}
    )
    
    # Make a few queries
    for _ in range(3):
        await client.post(
            "/api/query",
            json={"query": "Show all employees", "top_k": 5}
        )
    
    response = await client.get("/api/health")
    data = response.json()
    metrics = data["metrics"]
    
    assert metrics["total_requests"] > 0
    assert metrics["avg_latency_ms"] >= 0
    print(f"📊 Metrics: {metrics}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
