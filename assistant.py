# assistant.py - the job assistant (used by the chat window) (keyword based, no paid AI, no API key needed)
#
# How it works:
#  1. read the message and find "keywords": skills, cities, job type, category, level
#  2. give every open job a score (how many keywords match it)
#  3. send back the best jobs with links
# It understands English, Roman Urdu (mujhe python job chahiye) and a few Urdu words.
import re
from flask import url_for
from models import Skill, City, JobType, JobCategory, ExperienceLevel, Company, CompanyReview
from sqlalchemy import func
from extensions import db
from insights import open_jobs_query

# ---- other spellings people write -> the real name in our database ----
SKILL_WORDS = {
    "js": "JavaScript", "javascript": "JavaScript", "java script": "JavaScript",
    "ml": "Machine Learning", "machine learning": "Machine Learning", "ai": "Machine Learning",
    "html": "HTML/CSS", "css": "HTML/CSS", "html/css": "HTML/CSS",
    "node": "Node.js", "nodejs": "Node.js", "node.js": "Node.js",
    "reactjs": "React", "react.js": "React",
    "powerbi": "Power BI", "power bi": "Power BI",
    "writing": "Content Writing", "content": "Content Writing",
    "پائتھن": "Python", "جاوا سکرپٹ": "JavaScript", "ایکسل": "Excel",
}
CITY_WORDS = {
    "lhr": "Lahore", "khi": "Karachi", "isb": "Islamabad", "pindi": "Rawalpindi", "rwp": "Rawalpindi",
    "لاہور": "Lahore", "کراچی": "Karachi", "اسلام آباد": "Islamabad",
    "راولپنڈی": "Rawalpindi", "فیصل آباد": "Faisalabad", "دبئی": "Dubai",
}
TYPE_WORDS = {
    "full-time": "Full-time", "full time": "Full-time", "fulltime": "Full-time",
    "part-time": "Part-time", "part time": "Part-time", "parttime": "Part-time",
    "internship": "Internship", "intern": "Internship", "انٹرن شپ": "Internship",
    "remote": "Remote", "wfh": "Remote", "work from home": "Remote", "ریموٹ": "Remote",
    "contract": "Contract",
}
CATEGORY_WORDS = {
    "software": "Software Development", "developer": "Software Development", "programmer": "Software Development",
    "programming": "Software Development", "coding": "Software Development", "backend": "Software Development",
    "frontend": "Software Development", "web": "Software Development",
    "data": "Data Science", "analytics": "Data Science", "analyst": "Data Science", "data science": "Data Science",
    "design": "Design", "designer": "Design", "ui": "Design", "ux": "Design", "graphic": "Design",
    "marketing": "Marketing", "seo": "Marketing", "social media": "Marketing",
    "teacher": "Teaching", "teaching": "Teaching", "tutor": "Teaching", "lecturer": "Teaching",
    "instructor": "Teaching", "ٹیچر": "Teaching",
    "finance": "Finance", "accountant": "Finance", "accounting": "Finance", "banking": "Finance",
    "health": "Healthcare", "nurse": "Healthcare", "doctor": "Healthcare", "medical": "Healthcare",
}
LEVEL_WORDS = {
    "fresher": "Fresher", "fresh graduate": "Fresher", "fresh": "Fresher", "entry level": "Fresher", "beginner": "Fresher",
    "junior": "Junior", "mid": "Mid Level", "mid level": "Mid Level", "intermediate": "Mid Level",
    "senior": "Senior", "expert": "Senior",
}

# ---- intent words ----
GREETINGS = {"hi", "hello", "hey", "hola", "salam", "slam", "assalam", "assalamualaikum", "aoa", "سلام", "السلام"}
THANKS = {"thanks", "thank", "thankyou", "shukriya", "shukria", "jazakallah", "شکریہ"}
HELP_WORDS = {"help", "madad", "مدد", "options", "menu"}
JOB_WORDS = {"job", "jobs", "naukri", "naukriyan", "nokri", "nokriyan", "kaam", "vacancy", "vacancies",
             "position", "positions", "hiring", "opening", "openings", "نوکری", "نوکریاں", "جاب"}
STATS_WORDS = {"rating", "ratings", "rated", "statistics", "stats", "trend", "trending", "graph", "ranking"}
COMPANY_WORDS = {"company", "companies", "employer", "employers", "کمپنی", "کمپنیاں"}
APPLY_PHRASES = ("how to apply", "how do i apply", "apply kaise", "kaise apply", "apply kese", "kese apply", "اپلائی")
STOP_WORDS = JOB_WORDS | GREETINGS | THANKS | HELP_WORDS | {
    "i", "want", "need", "for", "the", "and", "with", "any", "show", "find", "looking", "please", "plz",
    "mujhe", "chahiye", "chahye", "dikhao", "batao", "wali", "wala", "mein", "main", "ke", "liye", "koi", "hai", "hain"}

# words that tell us the user writes Roman Urdu (English letters, Urdu language)
ROMAN_URDU = {"mujhe", "muje", "mjhe", "chahiye", "chahye", "chahiyen", "naukri", "nokri", "kahan", "kidhar",
              "hain", "kya", "kaise", "kese", "dikhao", "dikha", "batao", "bataiye", "shukriya", "shukria",
              "madad", "nahi", "nahin", "wali", "wala", "walay", "koi", "mein", "liye", "kaam", "salam", "slam",
              "assalam", "assalamualaikum", "aoa"}

TEXT = {
    "en": {
        "greet": "Hello! I am the Job Assistant. Tell me your skills, city or job type and I will find jobs for you.\nExample: Python Lahore",
        "help": "I can:\n- find jobs from your skills, city, job type or level\n- show top rated companies\n- tell you how to apply\nTry: Remote jobs, or SQL Karachi, or Fresher design",
        "thanks": "You are welcome! Ask me anything else about jobs.",
        "apply": "To apply: 1) Register as a Candidate, 2) fill your profile and skills, 3) open a job and click Apply now, 4) write a short cover letter. You can track the status in My Applications.",
        "found": "I found {n} job(s) for you ({why}):",
        "latest": "Here are the latest jobs:",
        "none": "I could not find an open job for {why}. Try fewer words, for example only a skill like Python or only a city like Lahore.",
        "more": "See all matching jobs",
        "stats": "Top rated companies right now:\n{rows}\nOpen the Statistics page to see who is going up.",
        "stats_link": "Open Statistics page",
        "fallback": "I did not understand that. Type a skill, a city or a job type, for example: Python Lahore, Remote jobs, Fresher design.",
        "suggest": ["Python jobs in Lahore", "Remote jobs", "Fresher design jobs", "Top companies", "How to apply"],
    },
    "rur": {
        "greet": "Assalam o Alaikum! Main Job Assistant hoon. Apni skills, shehar ya job type batao, main jobs dhoond dunga.\nMisal: Python Lahore",
        "help": "Main ye kar sakta hoon:\n- skills, shehar, job type ya level se jobs dhoondna\n- top rated companies dikhana\n- apply karne ka tareeqa batana\nKoshish karo: Remote jobs, ya SQL Karachi, ya Fresher design",
        "thanks": "Koi baat nahi! Jobs ke baare mein aur kuch poochna ho to batao.",
        "apply": "Apply karne ke liye: 1) Candidate ke taur par register karo, 2) profile aur skills bharo, 3) job kholo aur Apply now dabao, 4) chhota sa cover letter likho. Status My Applications mein nazar aayega.",
        "found": "Mujhe aap ke liye {n} job(s) mili hain ({why}):",
        "latest": "Ye sab se nayi jobs hain:",
        "none": "{why} ke liye koi open job nahi mili. Kam alfaaz likho, jaise sirf skill (Python) ya sirf shehar (Lahore).",
        "more": "Saari matching jobs dekho",
        "stats": "Abhi ki top rated companies:\n{rows}\nKaun upar ja raha hai wo Statistics page par dekho.",
        "stats_link": "Statistics page kholo",
        "fallback": "Mujhe samajh nahi aaya. Skill, shehar ya job type likho, jaise: Python Lahore, Remote jobs, Fresher design.",
        "suggest": ["Python jobs Lahore mein", "Remote jobs", "Fresher design jobs", "Top companies", "Apply kaise karun"],
    },
    "ur": {
        "greet": "السلام علیکم! میں جاب اسسٹنٹ ہوں۔ اپنی مہارت، شہر یا جاب کی قسم بتائیں، میں نوکریاں ڈھونڈ دوں گا۔\nمثال: Python لاہور",
        "help": "میں یہ کر سکتا ہوں:\n- مہارت، شہر یا جاب کی قسم سے نوکری ڈھونڈنا\n- بہترین کمپنیاں دکھانا\n- اپلائی کا طریقہ بتانا",
        "thanks": "کوئی بات نہیں! نوکریوں کے بارے میں اور کچھ پوچھنا ہو تو بتائیں۔",
        "apply": "اپلائی کرنے کے لیے: پہلے Candidate کے طور پر رجسٹر کریں، پروفائل اور مہارتیں بھریں، پھر جاب کھول کر Apply now دبائیں اور مختصر کور لیٹر لکھیں۔",
        "found": "مجھے آپ کے لیے {n} نوکری(یاں) ملی ہیں ({why}):",
        "latest": "یہ تازہ ترین نوکریاں ہیں:",
        "none": "{why} کے لیے کوئی کھلی نوکری نہیں ملی۔ کم الفاظ لکھیں، جیسے صرف Python یا صرف لاہور۔",
        "more": "تمام نوکریاں دیکھیں",
        "stats": "اس وقت کی بہترین کمپنیاں:\n{rows}\nکون اوپر جا رہا ہے یہ Statistics صفحے پر دیکھیں۔",
        "stats_link": "Statistics صفحہ کھولیں",
        "fallback": "مجھے سمجھ نہیں آئی۔ مہارت، شہر یا جاب کی قسم لکھیں، مثلاً: Python لاہور۔",
        "suggest": ["Python لاہور", "Remote jobs", "Top companies"],
    },
}


def detect_language(text, tokens):
    if re.search(r"[؀-ۿ]", text):
        return "ur"
    if ROMAN_URDU & set(tokens):
        return "rur"
    return "en"


def has_word(text, word):
    """whole word match, works for english and urdu letters"""
    return re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", text) is not None


def find_names(text, names, aliases):
    """returns the set of real names (from the database) that are written in the text"""
    found = set()
    lower_map = {n.lower(): n for n in names}
    for word, real in list(lower_map.items()) + [(a, r) for a, r in aliases.items() if r in names]:
        if has_word(text, word):
            found.add(real)
    return found


def understand(text):
    """find all the keywords of the message"""
    skills = find_names(text, [s.name for s in Skill.query.all()], SKILL_WORDS)
    cities = find_names(text, [c.name for c in City.query.all()], CITY_WORDS)
    types = find_names(text, [t.name for t in JobType.query.all()], TYPE_WORDS)
    categories = find_names(text, [c.name for c in JobCategory.query.all()], CATEGORY_WORDS)
    levels = find_names(text, [l.name for l in ExperienceLevel.query.all()], LEVEL_WORDS)
    return skills, cities, types, categories, levels


def score_job(job, skills, cities, types, categories, levels, words):
    score = 0
    job_skills = {js.skill.name for js in job.job_skills}
    job_cities = {loc.city.name for loc in job.locations}
    score += 3 * len(skills & job_skills)
    score += 2 * len(cities & job_cities)
    score += 2 * (1 if job.job_type.name in types else 0)
    score += 2 * (1 if job.category.name in categories else 0)
    score += 1 * (1 if job.level.name in levels else 0)
    title = job.title.lower()
    score += sum(1 for w in words if len(w) >= 4 and w in title)
    return score


def job_to_dict(job):
    return {
        "title": job.title,
        "company": job.company.name,
        "city": ", ".join(loc.city.name for loc in job.locations) or "Any city",
        "type": job.job_type.name,
        "salary": job.salary_range.label if job.salary_range else "Salary not shown",
        "url": url_for("main.job_detail", job_id=job.id),
    }


def top_companies():
    rows = db.session.query(Company.name, func.avg(CompanyReview.rating), func.count(CompanyReview.id)).join(
        CompanyReview, CompanyReview.company_id == Company.id).group_by(Company.id, Company.name).order_by(
        func.avg(CompanyReview.rating).desc(), func.count(CompanyReview.id).desc()).limit(3).all()
    return [f"{i}. {name} - {float(avg):.1f}/5 ({count} reviews)" for i, (name, avg, count) in enumerate(rows, 1)]


def answer(message):
    """main function: takes the user's message, returns a dictionary for the chat window"""
    text = message.strip().lower()
    words = re.findall(r"\w+", text)
    lang = detect_language(text, words)
    t = TEXT[lang]
    reply = {"reply": "", "jobs": [], "link": None, "suggestions": t["suggest"], "lang": lang}

    skills, cities, types, categories, levels = understand(text)
    has_filters = bool(skills or cities or types or categories or levels)
    word_set = set(words)
    asks_for_jobs = bool(JOB_WORDS & word_set)

    # simple talk first (only when the user did not ask for any job)
    if not has_filters and not asks_for_jobs:
        if any(p in text for p in APPLY_PHRASES):
            reply["reply"] = t["apply"]
        elif (STATS_WORDS | COMPANY_WORDS) & word_set or "top company" in text or "best company" in text:
            reply["reply"] = t["stats"].format(rows="\n".join(top_companies()) or "-")
            reply["link"] = {"label": t["stats_link"], "url": url_for("main.statistics")}
        elif HELP_WORDS & word_set:
            reply["reply"] = t["help"]
        elif THANKS & word_set:
            reply["reply"] = t["thanks"]
        elif GREETINGS & word_set:
            reply["reply"] = t["greet"]
        else:
            reply["reply"] = t["fallback"]
        return reply

    # job search
    extra_words = [w for w in words if w not in STOP_WORDS]
    jobs = open_jobs_query().all()
    scored = []
    for job in jobs:
        s = score_job(job, skills, cities, types, categories, levels, extra_words)
        if s > 0 or not has_filters:
            scored.append((s, job.created_at, job))
    scored.sort(key=lambda row: (row[0], row[1]), reverse=True)
    best = [job for _, _, job in scored[:5]]

    why = ", ".join(sorted(skills | cities | types | categories | levels)) or "-"
    if not has_filters:
        reply["reply"] = t["latest"]
    elif best:
        reply["reply"] = t["found"].format(n=len(scored), why=why)
    else:
        reply["reply"] = t["none"].format(why=why)
    reply["jobs"] = [job_to_dict(job) for job in best]

    # link to the normal search page with the filters we can pass (city, type, category)
    params = {}
    if len(cities) == 1:
        params["city"] = City.query.filter_by(name=next(iter(cities))).first().id
    if len(types) == 1:
        params["job_type"] = JobType.query.filter_by(name=next(iter(types))).first().id
    if len(categories) == 1:
        params["category"] = JobCategory.query.filter_by(name=next(iter(categories))).first().id
    if best:
        reply["link"] = {"label": t["more"], "url": url_for("main.jobs", **params)}
    return reply
