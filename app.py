from flask import Flask, render_template, request
import spacy

# Load NLP model
nlp = spacy.load("en_core_web_sm")

app = Flask(__name__)

# ATS keywords
keywords = [
    "python","java","sql","html","css","javascript",
    "flask","django","machine","learning","data",
    "analysis","api","git","react","node"
]

# ---------------------------------
# Resume Score Function
# ---------------------------------
def calculate_resume_score(data):

    text = (
        data["skills"] + " " +
        data["projects"] + " " +
        data["experience"]
    )

    doc = nlp(text.lower())

    score = 0

    for token in doc:
        if token.text in keywords:
            score += 4

    if len(data["skills"]) > 20:
        score += 15

    if len(data["projects"]) > 60:
        score += 15

    if data["experience"]:
        score += 15

    if data["certifications"]:
        score += 10

    if data["education"]:
        score += 10

    return min(score,100)


# ---------------------------------
# Smart Suggestion Generator
# ---------------------------------
def generate_suggestions(data):

    suggestions = set()

    resume_text = (
        data["objective"] + " " +
        data["skills"] + " " +
        data["projects"] + " " +
        data["experience"] + " " +
        data["certifications"]
    )

    doc = nlp(resume_text.lower())

    tokens = [token.text for token in doc]

    tech_keywords = [
        "python","java","sql","html","css","javascript",
        "react","node","flask","django","git",
        "machine","learning","data","analysis","api"
    ]

    found_skills = [skill for skill in tech_keywords if skill in tokens]
    missing_skills = set(tech_keywords) - set(found_skills)

    action_verbs = [
        "developed","built","designed","implemented",
        "optimized","created","led","managed",
        "improved","engineered","automated"
    ]

    action_count = sum(1 for word in tokens if word in action_verbs)

    if len(data["skills"].split(",")) < 5:
        suggestions.add(
        "Your resume lists very few skills. Add more technical and soft skills relevant to your role."
        )

    if len(data["projects"]) < 60:
        suggestions.add(
        "Your projects section is too short. Explain the problem solved, technologies used, and your contribution."
        )

    if not data["experience"]:
        suggestions.add(
        "Your resume does not include internship or work experience."
        )

    if not data["certifications"]:
        suggestions.add(
        "Adding certifications from platforms like Coursera or Udemy can strengthen your profile."
        )

    if not data["github"]:
        suggestions.add(
        "Include your GitHub profile to showcase your projects."
        )

    if len(data["objective"]) < 40:
        suggestions.add(
        "Your career objective is too brief. Expand it to explain your professional goals."
        )

    if len(found_skills) < 4:
        suggestions.add(
        "Consider adding or learning skills like: " +
        ", ".join(list(missing_skills)[:5])
        )

    if action_count < 2:
        suggestions.add(
        "Use strong action verbs like 'Developed', 'Designed', or 'Implemented' to describe achievements."
        )

    if len(suggestions) == 0:
        suggestions.add(
        "Excellent resume! It contains strong skills and good structure."
        )

    return list(suggestions)


# ---------------------------------
# Job Description Matching
# ---------------------------------
def job_match_score(data, job_description):

    resume_text = (
        data["skills"] + " " +
        data["projects"] + " " +
        data["experience"]
    )

    resume_doc = nlp(resume_text.lower())
    job_doc = nlp(job_description.lower())

    resume_words = set([token.text for token in resume_doc])
    job_words = set([token.text for token in job_doc])

    common_words = resume_words.intersection(job_words)

    if len(job_words) == 0:
        return 0, []

    match_score = int((len(common_words) / len(job_words)) * 100)

    missing_keywords = job_words - resume_words

    return match_score, list(missing_keywords)[:8]


# ---------------------------------
# Home Page
# ---------------------------------
@app.route("/")
def home():
    return render_template("index.html")


# ---------------------------------
# Generate Resume
# ---------------------------------
@app.route("/generate", methods=["POST"])
def generate():

    data = {

        "name": request.form.get("name",""),
        "email": request.form.get("email",""),
        "phone": request.form.get("phone",""),
        "role": request.form.get("role",""),
        "objective": request.form.get("objective",""),
        "education": request.form.get("education",""),
        "skills": request.form.get("skills",""),
        "projects": request.form.get("projects",""),
        "experience": request.form.get("experience",""),
        "certifications": request.form.get("certifications",""),
        "languages": request.form.get("languages",""),
        "hobbies": request.form.get("hobbies",""),
        "tools": request.form.get("tools",""),
        "github": request.form.get("github","")

    }

    template = request.form.get("template")
    job_description = request.form.get("job_description","")

    score = calculate_resume_score(data)
    suggestions = generate_suggestions(data)

    match_score = 0
    missing_skills = []

    if job_description:
        match_score, missing_skills = job_match_score(data, job_description)

    # Template Selection
    if template == "harvard":
        return render_template(
            "resume_harvard.html",
            data=data,
            score=score,
            suggestions=suggestions,
            match_score=match_score,
            missing_skills=missing_skills
        )

    elif template == "minimalist":
        return render_template(
            "resume_minimalist.html",
            data=data,
            score=score,
            suggestions=suggestions,
            match_score=match_score,
            missing_skills=missing_skills
        )

    elif template == "sidebar":
        return render_template(
            "resume_sidebar.html",
            data=data,
            score=score,
            suggestions=suggestions,
            match_score=match_score,
            missing_skills=missing_skills
        )

    elif template == "developer":
        return render_template(
            "resume_developer.html",
            data=data,
            score=score,
            suggestions=suggestions,
            match_score=match_score,
            missing_skills=missing_skills
        )

    else:
        return render_template(
            "resume_infographic.html",
            data=data,
            score=score,
            suggestions=suggestions,
            match_score=match_score,
            missing_skills=missing_skills
        )


# ---------------------------------
# Run Server
# ---------------------------------
if __name__ == "__main__":
    app.run(debug=True)