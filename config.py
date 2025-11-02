# config.py

# --- 1. Your Job Preferences ---
# This multiline string is sent to the AI to define your "perfect" job.
# It's based on your resume and the roles you're targeting.
#
# TODO: Edit the "My personal preferences" section.
#
MY_PREFERENCES = """
I am a Fullstack Developer and Software Engineer with 3+ years of experience[cite: 6].
I specialize in building scalable, high-performance web applications[cite: 6].

My target roles are: Frontend Developer, Fullstack Developer, Software Engineer, Software Development Engineer, Frontend Engineer, or Fullstack Engineer.

Here is a summary of my technical skills:
- **Languages:** JavaScript (ES6+), Python [cite: 8]
- **Frameworks:** React.js, Vue.js, Express.js [cite: 9]
- **Backend & Databases:** Node.js, MongoDB, PostgreSQL [cite: 10]
- **Tools & DevOps:** Git, GitLab, Docker, Webpack, CI/CD (GitLab CI) [cite: 11]

My experience includes building React-based tools [cite: 16], developing Node.js/Express microservices [cite: 22], creating RESTful APIs [cite: 24], and optimizing performance with SSR and caching[cite: 23].

--- My personal preferences ---
I am targeting roles in the following locations and types:

1.  **Fully Remote:**
    * Open to fully remote positions globally.

2.  **In-Office or Hybrid:**
    * Bangalore, India
    * Mumbai, India
    * Dubai, UAE
    * Qatar
    * Netherlands
    * Poland
    * Sweden
    * United Kingdom (UK)
    * United States (USA)

I am NOT interested in roles in the gambling industry.
"""


# --- 2. Job Board URLs ---
# This is a list of URLs for the script to scrape.
#
# TODO: Go to these sites and create a search for your target roles
# (e.g., "Fullstack Developer" + "Remote"). Then, copy the URL
# from your browser's address bar and paste it here.
#
JOB_URLS = [
    # Example: LinkedIn for "Fullstack Engineer"
    "https://www.linkedin.com/jobs/search/?keywords=Fullstack%20Engineer",
    
    # Example: LinkedIn for "Frontend Engineer"
    "https://www.linkedin.com/jobs/search/?keywords=Frontend%20Engineer",
    
    # Example: WeWorkRemotely for "Software Engineer"
    "https://weworkremotely.com/remote-jobs/search?term=Software+Engineer",
    
    # Example: Indeed for "Fullstack Developer"
    "https://www.indeed.com/jobs?q=Fullstack+Developer",
    
    # Add more URLs as you find them...
]