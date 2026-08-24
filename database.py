import sqlite3

class DatabaseHandler:
    """Handles SQLite database storage for parsed resumes and evaluation results."""
    
    def __init__(self, db_path: str = "resumes_database.db"):
        self.db_path = db_path
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        """Initializes relational tables for parsed resumes and candidate evaluations."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS resumes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    candidate_name TEXT,
                    email TEXT,
                    phone TEXT,
                    skills TEXT,
                    raw_text TEXT,
                    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS evaluations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    resume_id INTEGER,
                    job_title TEXT,
                    job_description TEXT,
                    match_score REAL,
                    fit_verdict TEXT,
                    strengths TEXT,
                    gaps TEXT,
                    justification TEXT,
                    evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(resume_id) REFERENCES resumes(id)
                )
            ''')
            conn.commit()

    def save_resume(self, parsed_data: dict) -> int:
        """Saves a parsed resume to the database and returns its assigned record ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO resumes (candidate_name, email, phone, skills, raw_text)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                parsed_data["candidate_name"],
                parsed_data["email"],
                parsed_data["phone"],
                ", ".join(parsed_data.get("skills", [])),
                parsed_data["raw_text"]
            ))
            conn.commit()
            return cursor.lastrowid

    def save_evaluation(self, resume_id: int, job_title: str, job_desc: str, eval_data: dict):
        """Stores candidate evaluation metrics and LLM justification."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO evaluations 
                (resume_id, job_title, job_description, match_score, fit_verdict, strengths, gaps, justification)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                resume_id,
                job_title,
                job_desc,
                eval_data.get("match_score", 0.0),
                eval_data.get("fit_verdict", "Unrated"),
                ", ".join(eval_data.get("strengths", [])),
                ", ".join(eval_data.get("gaps", [])),
                eval_data.get("justification", "")
            ))
            conn.commit()

    def fetch_all_evaluations(self):
        """Retrieves candidate records and screening scores."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = '''
                SELECT r.id, r.candidate_name, r.email, r.phone, r.skills,
                       e.job_title, e.match_score, e.fit_verdict, e.strengths, e.gaps, e.justification, e.evaluated_at
                FROM resumes r
                JOIN evaluations e ON r.id = e.resume_id
                ORDER BY e.match_score DESC
            '''
            cursor.execute(query)
            rows = cursor.fetchall()
            
            results = []
            for row in rows:
                results.append({
                    "resume_id": row[0],
                    "candidate_name": row[1],
                    "email": row[2],
                    "phone": row[3],
                    "skills": row[4],
                    "job_title": row[5],
                    "match_score": row[6],
                    "fit_verdict": row[7],
                    "strengths": row[8],
                    "gaps": row[9],
                    "justification": row[10],
                    "evaluated_at": row[11]
                })
            return results
