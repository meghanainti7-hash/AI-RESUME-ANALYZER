class ResumeAnalyzer:
    def __init__(self):
        # 10 Role Benchmarks
        self.role_benchmarks = {
            "software_developer": ["Data Structures", "Algorithms", "Java", "C++", "Python", "OOPS", "DBMS", "Git", "System Design", "SQL"],
            "backend_developer": ["Java", "Python", "Node", "Spring Boot", "Django", "SQL", "Postgresql", "Rest Api", "Docker", "Git"],
            "web_developer": ["Html", "Css", "Javascript", "React", "Node", "Git", "Rest Api", "Responsive Design"],
            "full_stack": ["Javascript", "React", "Node", "Express", "Python", "SQL", "Mongodb", "Git", "Rest Api", "Docker"],
            "data_analyst": ["Python", "SQL", "Excel", "Tableau", "Power Bi", "Pandas", "Numpy", "Data Visualization", "Statistics"],
            "data_scientist": ["Python", "SQL", "Machine Learning", "Pandas", "Numpy", "Scikit-Learn", "Tensorflow", "Pytorch", "Deep Learning"],
            "ai_engineer": ["Python", "Genai", "Prompt Engineering", "Nlp", "Pytorch", "Tensorflow", "Deep Learning", "Rest Api", "Git"],
            "devops": ["Linux", "Docker", "Kubernetes", "AWS", "Git", "CI/CD", "Terraform", "Python", "Bash"],
            "cybersecurity": ["Cybersecurity", "Network Security", "Linux", "Ethical Hacking", "Wireshark", "Python", "Penetration Testing"],
            "mobile_developer": ["Flutter", "React Native", "Kotlin", "Swift", "Rest Api", "Git", "Android Development"]
        }

    def analyze(self, parsed_data, target_role="software_developer"):
        text = parsed_data.get("text", "")
        contact = parsed_data.get("contact_info", {})
        found_skills = parsed_data.get("skills", [])

        benchmark_skills = self.role_benchmarks.get(target_role, self.role_benchmarks["software_developer"])

        found_skills_lower = [s.lower() for s in found_skills]
        missing_skills = [s for s in benchmark_skills if s.lower() not in found_skills_lower]
        matched_skills = [s for s in benchmark_skills if s.lower() in found_skills_lower]

        # --- FORMAT & STRUCTURE CHECKS ---
        text_lower = text.lower()
        word_count = len(text.split())

        format_checks = {
            "has_education": any(header in text_lower for header in ["education", "academic", "qualification"]),
            "has_projects": any(header in text_lower for header in ["project", "projects", "key projects"]),
            "has_skills": any(header in text_lower for header in ["skills", "technical skills", "technologies"]),
            "has_experience": any(header in text_lower for header in ["experience", "internship", "work history"]),
            "good_length": 150 <= word_count <= 800
        }

        # --- SCORE CALCULATION (100 pts max) ---
        score = 0
        
        # Contact info (30 pts)
        if contact.get("email"): score += 10
        if contact.get("phone"): score += 5
        if contact.get("linkedin"): score += 10
        if contact.get("github"): score += 5

        # Format Structure (20 pts)
        if format_checks["has_education"]: score += 5
        if format_checks["has_projects"]: score += 5
        if format_checks["has_skills"]: score += 5
        if format_checks["good_length"]: score += 5

        # Role Skill Match (50 pts max)
        if len(benchmark_skills) > 0:
            skill_percentage = len(matched_skills) / len(benchmark_skills)
            score += int(skill_percentage * 50)

        # --- ACTIONABLE IMPROVEMENTS ---
        suggestions = []

        # Contact Feedback
        if not contact.get("email"): suggestions.append("Add a professional Email address at the top.")
        if not contact.get("phone"): suggestions.append("Include a contact Phone number.")
        if not contact.get("linkedin"): suggestions.append("Add your LinkedIn profile link.")
        if not contact.get("github"): suggestions.append("Add your GitHub or project portfolio URL.")

        # Formatting Feedback
        if not format_checks["has_education"]:
            suggestions.append("Format Issue: Add a clear 'Education' section heading so ATS scanners locate your degree.")
        if not format_checks["has_projects"]:
            suggestions.append("Format Issue: Add a dedicated 'Projects' section heading to showcase hands-on work.")
        if not format_checks["has_skills"]:
            suggestions.append("Format Issue: Use a clear 'Technical Skills' heading instead of embedding skills inside paragraphs.")
        if word_count < 150:
            suggestions.append("Format Issue: Resume content is too brief. Add project details, responsibilities, or certifications.")

        # Skill Feedback
        role_readable_name = target_role.replace('_', ' ').title()
        if missing_skills:
            top_missing = ", ".join(missing_skills[:3])
            suggestions.append(f"To match recruiter expectations for a {role_readable_name}, prioritize adding skills like {top_missing}.")

        return {
            "score": score,
            "contact_info": contact,
            "skills": found_skills,
            "missing_skills": missing_skills,
            "format_checks": format_checks,
            "suggestions": suggestions,
            "target_role": role_readable_name
        }