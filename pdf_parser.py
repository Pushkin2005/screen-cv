import re
from typing import Dict, List, Any
from pypdf import PdfReader

# Taxonomy keyword matching fallback
SKILL_KEYWORDS = [
    "python", "java", "c++", "javascript", "typescript", "react", "node.js", "angular",
    "vue.js", "django", "flask", "fastapi", "sql", "postgresql", "mongodb", "aws", "azure",
    "docker", "kubernetes", "git", "ci/cd", "machine learning", "deep learning", "nlp",
    "tensorflow", "pytorch", "scikit-learn", "data analysis", "pandas", "numpy", "tableau",
    "power bi", "agile", "scrum", "project management", "rest api", "graphql"
]

class ResumeParser:
    """Parses PDF and plain text resumes into structured attributes."""
    
    @staticmethod
    def extract_text_from_pdf(file_stream) -> str:
        """Extracts raw text content from uploaded PDF file stream."""
        reader = PdfReader(file_stream)
        text = ""
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
        return text.strip()

    @staticmethod
    def extract_email(text: str) -> str:
        """Extracts candidate email using regular expressions."""
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        match = re.search(email_pattern, text)
        return match.group(0) if match else "N/A"

    @staticmethod
    def extract_phone(text: str) -> str:
        """Extracts candidate contact phone number using regular expressions."""
        phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        match = re.search(phone_pattern, text)
        return match.group(0) if match else "N/A"

    @staticmethod
    def extract_skills(text: str) -> List[str]:
        """Extracts candidate skills against known skill taxonomies."""
        lowered_text = text.lower()
        extracted = [skill for skill in SKILL_KEYWORDS if re.search(rf'\b{re.escape(skill)}\b', lowered_text)]
        return extracted

    @classmethod
    def parse(cls, file_stream, filename: str) -> Dict[str, Any]:
        """Main entry point to extract candidate details from resume documents."""
        if filename.lower().endswith(".pdf"):
            raw_text = cls.extract_text_from_pdf(file_stream)
        else:
            raw_text = file_stream.read().decode("utf-8", errors="ignore")

        lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
        candidate_name = lines[0] if lines else "Unknown Candidate"

        email = cls.extract_email(raw_text)
        phone = cls.extract_phone(raw_text)
        skills = cls.extract_skills(raw_text)

        return {
            "candidate_name": candidate_name,
            "email": email,
            "phone": phone,
            "skills": skills,
            "raw_text": raw_text
        }