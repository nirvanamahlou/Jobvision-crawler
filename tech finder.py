import json
import re
from collections import Counter
from pathlib import Path

# 1. Define your file path
FILE_PATH = Path(r"E:\Projects\jobvision-crawler\job_applications.json")

# 2. Centralized Keyword Map (Handles English, Persian, Synonyms, and Formatting)
TECH_MAP = {
    # --- Backend & Core ---
    "python": "Python", "پایتون": "Python",
    "django": "Django", "جنگو": "Django",
    "fastapi": "FastAPI", "flask": "Flask",
    "java": "Java", "جاوا": "Java",
    "spring": "Spring",
    "javascript": "JavaScript", "جاوا اسکریپت": "JavaScript", "js": "JavaScript",
    "node.js": "Node.js", "nodejs": "Node.js", "نود جی اس": "Node.js",
    "c#": "C#", "سی شارپ": "C#",
    ".net": ".NET", "دات نت": ".NET", "dotnet": ".NET",
    "php": "PHP", "پی اچ پی": "PHP",
    "laravel": "Laravel", "لاراول": "Laravel",
    "go": "Go", "golang": "Go", "گو": "Go",
    "ruby": "Ruby", "rails": "Ruby on Rails", "rust": "Rust",
    
    # --- Databases ---
    "sql": "SQL", "اس کیو ال": "SQL",
    "mysql": "MySQL", "postgresql": "PostgreSQL", "postgres": "PostgreSQL",
    "mongodb": "MongoDB", "مونگو": "MongoDB",
    "redis": "Redis", "ردیس": "Redis",
    "elasticsearch": "Elasticsearch", "elastic search": "Elasticsearch",
    "graphql": "GraphQL",
    "oracle database": "Oracle Database", "oracle": "Oracle Database", "اوراکل": "Oracle Database",
    "pl-sql": "PL/SQL", "pl/sql": "PL/SQL",
    "t-sql": "T-SQL", "tsql": "T-SQL",
    "sql server": "SQL Server", "sqlserver": "SQL Server",

    # --- Frontend ---
    "react": "React", "ریکت": "React", "ری اکت": "React",
    "vue": "Vue.js", "vue.js": "Vue.js", "ویو": "Vue.js",
    "angular": "Angular", "انگولار": "Angular",
    "next.js": "Next.js", "nextjs": "Next.js", "نکست": "Next.js",
    "nuxt": "Nuxt.js", "typescript": "TypeScript", "تایپ اسکریپت": "TypeScript",
    "html": "HTML", "css": "CSS", "sass": "Sass",
    "tailwind": "Tailwind CSS", "bootstrap": "Bootstrap",
    "webpack": "Webpack", "vite": "Vite",
    "flutter": "Flutter", "فلاتر": "Flutter",
    "react native": "React Native",

    # --- AI Engineer & Data Science ---
    "artificial intelligence": "Artificial Intelligence", "هوش مصنوعی": "Artificial Intelligence", "ai": "Artificial Intelligence",
    "machine learning": "Machine Learning", "یادگیری ماشین": "Machine Learning", "ml": "Machine Learning",
    "deep learning": "Deep Learning", "یادگیری عمیق": "Deep Learning",
    "data science": "Data Science", "علوم داده": "Data Science", "دانشمند داده": "Data Science",
    "data mining": "Data Mining", "داده کاوی": "Data Mining",
    "computer vision": "Computer Vision", "بینایی ماشین": "Computer Vision", "پردازش تصویر": "Computer Vision",
    "pytorch": "PyTorch", "پایتورچ": "PyTorch",
    "tensorflow": "TensorFlow", "تنسورفلو": "TensorFlow",
    "scikit-learn": "Scikit-Learn", "sklearn": "Scikit-Learn",
    "keras": "Keras", "کرس": "Keras",
    "opencv": "OpenCV", "pandas": "Pandas", "numpy": "NumPy",
    "hugging face": "Hugging Face", "huggingface": "Hugging Face",
    "langchain": "LangChain", "llamaindex": "LlamaIndex",
    "openai": "OpenAI", "crewai": "CrewAI",
    "r programming": "R", "زبان r": "R",
    "jupyter": "Jupyter", "databricks": "Databricks",
    "vertex ai": "Vertex AI", "sagemaker": "SageMaker", "mlflow": "MLflow",
    "arima": "ARIMA", "prophet": "Prophet", "xgboost": "XGBoost",
    "lstm": "LSTM", "yolo": "YOLO",

    # --- DevOps & Cloud ---
    "docker": "Docker", "داکر": "Docker",
    "kubernetes": "Kubernetes", "k8s": "Kubernetes", "کوبرنتیز": "Kubernetes",
    "git": "Git", "گیت": "Git",
    "github": "GitHub", "گیت هاب": "GitHub",
    "gitlab": "GitLab", "گیت لب": "GitLab",
    "linux": "Linux", "لینوکس": "Linux",
    "jenkins": "Jenkins", "جنکینز": "Jenkins",
    "ansible": "Ansible", "terraform": "Terraform",
    "aws": "AWS", "azure": "Azure", "gcp": "GCP",
    "ci/cd": "CI/CD", "cicd": "CI/CD",
    "prometheus": "Prometheus", "grafana": "Grafana",
    "nginx": "Nginx", "apache": "Apache",
    "rabbitmq": "RabbitMQ", "celery": "Celery",

    # --- Business Intelligence (BI) & Analytics ---
    "power bi": "Power BI", "powerbi": "Power BI", "پاور بی آی": "Power BI", "پاوربی آی": "Power BI",
    "tableau": "Tableau", "تبلو": "Tableau",
    "qlik": "Qlik", "qlikview": "QlikView", "کلیک ویو": "QlikView",
    "looker": "Looker",
    "excel": "Microsoft Excel", "اکسل": "Microsoft Excel",
    "etl": "ETL", "dbt": "dbt",
    "ssis": "SSIS", "ssas": "SSAS", "ssrs": "SSRS",
    "dax": "DAX", "mdx": "MDX", "power query": "Power Query",
    "data warehouse": "Data Warehouse", "انبار داده": "Data Warehouse",
    "olap": "OLAP", "comfar": "COMFAR", "کامفار": "COMFAR",
    "spss": "SPSS", "business intelligence": "Business Intelligence", "هوش تجاری": "Business Intelligence", "bi": "Business Intelligence",

    # --- SEO ---
    "seo": "SEO", "سئو": "SEO", "بهینه سازی موتور جستجو": "SEO",
    "google analytics": "Google Analytics", "گوگل آنالیتیکس": "Google Analytics", "ga4": "Google Analytics",
    "google search console": "Google Search Console", "سرچ کنسول": "Google Search Console", "gsc": "Google Search Console",
    "semrush": "SEMrush", "ahrefs": "Ahrefs",
    "screaming frog": "Screaming Frog", "screamingfrog": "Screaming Frog",
    "mozhub": "Moz", "moz": "Moz",
    "google tag manager": "Google Tag Manager", "gtm": "Google Tag Manager", "تگ منیجر": "Google Tag Manager",

    # --- QA Automation ---
    "selenium": "Selenium", "سلنیوم": "Selenium",
    "cypress": "Cypress", "playwright": "Playwright",
    "appium": "Appium", "postman": "Postman", "پستمن": "Postman",
    "jmeter": "JMeter", "kibana": "Kibana"
}

# 3. Pre-compile Regex for maximum performance
# Sort keys by length descending to match larger phrases before single words (e.g. 'sql server' before 'sql')
SORTED_KEYS = sorted(TECH_MAP.keys(), key=len, reverse=True)
ESCAPED_KEYS = [re.escape(k) for k in SORTED_KEYS]

# (?<!\w) and (?!\w) act like \b but safely accommodate special characters (#, .) and Persian letters
PATTERN = re.compile(r'(?<!\w)(?:' + '|'.join(ESCAPED_KEYS) + r')(?!\w)', re.IGNORECASE)

def load_jobs_data(filepath):
    """Reads the Persian JSON file safely with UTF-8 encoding."""
    try:
        with open(filepath, 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"❌ Error: Could not find the file at {filepath}")
        return []
    except json.JSONDecodeError:
        print(f"❌ Error: Failed to parse JSON. Check if the file is valid.")
        return []

def stringify_job_object(obj):
    """Recursively and efficiently converts all JSON strings to a single flat text blob."""
    if isinstance(obj, dict):
        return " ".join(stringify_job_object(v) for v in obj.values())
    elif isinstance(obj, list):
        return " ".join(stringify_job_object(item) for item in obj)
    elif isinstance(obj, str):
        return obj
    elif isinstance(obj, (int, float)):
        return str(obj)
    return ""

def extract_technologies(text):
    """Finds and standardizes technology keywords using pre-compiled regex."""
    if not text:
        return set()
    
    # Find all regex matches
    matches = PATTERN.findall(text.lower())
    
    # Map raw matches to Standardized Names & Deduplicate using a Set
    standardized_techs = {TECH_MAP[match] for match in matches if match in TECH_MAP}
    
    # Domain specific rule: If nested DBs exist, explicitly add general "SQL" to the tally
    if any(db in standardized_techs for db in ["T-SQL", "PL/SQL", "SQL Server"]):
        standardized_techs.add("SQL")
        
    return list(standardized_techs)

def main():
    print("⏳ Loading JobVision data...")
    jobs = load_jobs_data(FILE_PATH)
    
    if not jobs:
        return

    # Handle standard array or dict structures seamlessly
    job_list = jobs if isinstance(jobs, list) else jobs.get('jobs', list(jobs.values())[0])
    if not isinstance(job_list, list) or not job_list:
        print("❌ No job listings array found inside the JSON file.")
        return

    total_jobs = len(job_list)
    print(f"🔍 Analyzing {total_jobs} job postings across all target domains...")
    
    all_extracted_techs = []
    
    for job in job_list:
        full_text = stringify_job_object(job)
        techs_in_job = extract_technologies(full_text)
        all_extracted_techs.extend(techs_in_job)

    # Accumulate totals
    tech_counts = Counter(all_extracted_techs)
    
    print("\n=======================================================")
    print("📊 DEMANDED KEYWORDS (BE, FE, AI, DATA, DEVOPS, BI, SEO)")
    print("=======================================================")
    
    if not tech_counts:
        print("❌ No matching technologies found.")
        return

    for rank, (tech, count) in enumerate(tech_counts.most_common(), 1):
        percentage = (count / total_jobs) * 100
        print(f"{rank:2d}. {tech:<25} | {count:3d} jobs ({percentage:.1f}%)")

if __name__ == "__main__":
    main()