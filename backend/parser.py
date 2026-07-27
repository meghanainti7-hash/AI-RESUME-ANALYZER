import re
import pdfplumber

class ResumeParser:
    def __init__(self):
        pass

    def parse(self, pdf_path):
        text = ""
        extracted_links = []

        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"

                    if page.hyperlinks:
                        for hl in page.hyperlinks:
                            uri = hl.get("uri")
                            if uri:
                                extracted_links.append(uri)
        except Exception as e:
            print(f"Error reading PDF: {e}")

        all_content_to_search = text + " " + " ".join(extracted_links)

        # Contact Info Extraction
        email_match = re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', all_content_to_search)
        email = email_match.group(0) if email_match else None

        phone_match = re.search(r'\(?\+?\d{1,4}\)?[\s.-]?\d{3,5}[\s.-]?\d{3,5}', text)
        phone = phone_match.group(0) if phone_match else None

        linkedin_match = re.search(r'(https?://)?(www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+/?', all_content_to_search, re.IGNORECASE)
        linkedin = linkedin_match.group(0) if linkedin_match else None

        github_match = re.search(r'(https?://)?(www\.)?github\.com/[a-zA-Z0-9_-]+/?', all_content_to_search, re.IGNORECASE)
        github = github_match.group(0) if github_match else None

        # Comprehensive Skill Bank for CSE & IT roles
        all_possible_skills = [
            "python", "java", "c++", "c", "javascript", "typescript", "html", "css", "sql", "nosql",
            "data structures", "algorithms", "dsa", "oops", "object oriented programming", "system design",
            "git", "github", "rest api", "dbms", "operating systems", "computer networks",
            "react", "node", "express", "mongodb", "postgresql", "mysql", "spring boot", "django", "flask",
            "excel", "tableau", "power bi", "pandas", "numpy", "statistics", "data visualization",
            "machine learning", "scikit-learn", "tensorflow", "pytorch", "deep learning", "nlp", "genai", "prompt engineering",
            "docker", "kubernetes", "aws", "azure", "linux", "ci/cd", "terraform", "bash",
            "cybersecurity", "ethical hacking", "network security", "penetration testing", "wireshark",
            "flutter", "react native", "kotlin", "swift", "android development", "ios development"
        ]

        text_lower = text.lower()
        found_skills = []
        for skill in all_possible_skills:
            if re.search(r'\b' + re.escape(skill) + r'\b', text_lower):
                # Clean display formatting
                if skill.lower() in ["dsa", "oops", "dbms", "genai", "nlp", "ci/cd", "aws", "sql"]:
                    found_skills.append(skill.upper())
                else:
                    found_skills.append(skill.title())

        return {
            "text": text,
            "contact_info": {
                "email": email,
                "phone": phone,
                "linkedin": linkedin,
                "github": github
            },
            "skills": list(set(found_skills))
        }