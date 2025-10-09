"""Seed a demo SQLite database with employee data for testing."""
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path


def seed_demo_db(db_path: str = "./demo_employees.db"):
    db_file = Path(db_path)
    if db_file.exists():
        db_file.unlink()
    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    # Create employees table
    cur.execute("""
        CREATE TABLE employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            title TEXT NOT NULL,
            salary REAL NOT NULL,
            hire_date TEXT NOT NULL,
            skills TEXT
        )
    """)
    
    # Seed data
    this_year = datetime.now().year
    last_year = this_year - 1
    
    employees = [
        # Hired this year
        ("Alice Johnson", "Engineering", "Senior Software Developer", 120000, f"{this_year}-01-15", "Python, JavaScript, React, SQL"),
        ("Bob Smith", "Engineering", "Software Developer", 95000, f"{this_year}-03-20", "Python, Django, PostgreSQL"),
        ("Carol White", "Engineering", "DevOps Engineer", 105000, f"{this_year}-02-10", "Docker, Kubernetes, AWS, Python"),
        
        # Hired last year
        ("David Lee", "Engineering", "Lead Developer", 140000, f"{last_year}-06-01", "Python, JavaScript, Node.js, MongoDB"),
        ("Emma Davis", "Marketing", "Marketing Manager", 85000, f"{last_year}-04-15", "SEO, Content Marketing, Analytics"),
        ("Frank Wilson", "Sales", "Sales Director", 110000, f"{last_year}-08-20", "CRM, Salesforce, Negotiation"),
        
        # Older hires
        ("Grace Taylor", "Engineering", "Principal Engineer", 160000, f"{last_year - 1}-01-10", "Python, Java, System Design, Leadership"),
        ("Henry Brown", "HR", "HR Manager", 80000, f"{last_year - 2}-05-12", "Recruitment, Employee Relations, HRIS"),
        ("Ivy Martinez", "Finance", "Financial Analyst", 75000, f"{last_year - 1}-09-08", "Excel, Financial Modeling, SAP"),
        ("Jack Anderson", "Engineering", "Software Developer", 100000, f"{last_year}-11-03", "JavaScript, TypeScript, React, Node.js"),
    ]
    
    cur.executemany(
        "INSERT INTO employees (name, department, title, salary, hire_date, skills) VALUES (?, ?, ?, ?, ?, ?)",
        employees
    )
    
    conn.commit()
    conn.close()
    print(f"[SUCCESS] Seeded demo database at {db_path} with {len(employees)} employees")


if __name__ == "__main__":
    seed_demo_db()
