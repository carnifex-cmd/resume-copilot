import os
import json
import datetime
import re
import subprocess
import shutil
import google.generativeai as genai
from config import MY_PREFERENCES, JOB_URLS
from scraping.job_sites import scrape_jobs_from_all_sites

# --- Configuration & Setup ---
OUTPUT_PDF_DIR = "output/pdf"
OUTPUT_TEX_DIR = "output/tex"
OUTPUT_HTML_FILE = "output/applications_for_today.html"

try:
    with open("master_resume.txt", "r") as f:
        MASTER_RESUME = f.read()
except FileNotFoundError:
    print("Error: master_resume.txt not found.")
    exit(1)

try:
    with open("resume_template.tex", "r") as f:
        LATEX_TEMPLATE = f.read()
except FileNotFoundError:
    print("Error: resume_template.tex not found.")
    exit(1)

try:
    genai.configure(api_key=os.environ["GEMINI_API_KEY"])
except KeyError:
    print("Error: GEMINI_API_KEY environment variable not set.")
    exit(1)

# --- Helper Functions ---

def sanitize_filename(name: str) -> str:
    """Removes invalid characters from a string to create a valid filename."""
    name = re.sub(r'[^a-zA-Z0-9\s-]', '', name)
    name = re.sub(r'[\s-]+', '_', name)
    return name

def get_ai_refinement(job_posting: dict) -> dict | None:
    """
    Analyzes a job posting against the master resume using the Gemini API
    and returns a JSON object with tailored content.
    """
    model = genai.GenerativeModel('gemini-1.5-flash')
    generation_config = genai.GenerationConfig(response_mime_type="application/json")

    prompt = f"""
    You are an expert resume writer. Based on my master resume and the job description,
    generate tailored content for my LaTeX resume.

    **My Master Resume:**
    ```
    {MASTER_RESUME}
    ```
    **Job Description:**
    ```
    {job_posting['description']}
    ```
    ---
    Return *only* a valid JSON object. Do not include markdown (```json ... ```) wrappers.
    The LaTeX text MUST be valid (e.g., escape special characters like & with \\&).

    Here is the *exact* JSON structure to follow, using this example:

    {{
      "is_relevant": true,
      "justification": "This role is a strong fit, matching 4/5 key requirements.",
      "AI_SUMMARY": "A new summary, rewritten for this specific job...",
      "AI_WEBMD_BULLETS": "\\item Tailored bullet point one based on job description.\\n\\item Tailored bullet point two that highlights matching skills."
    }}
    """

    try:
        response = model.generate_content(prompt, generation_config=generation_config)
        return json.loads(response.text)
    except Exception as e:
        print(f"Error during AI refinement for {job_posting.get('title')}: {e}")
        return None

def generate_pdf_resume(job_data: dict) -> str | None:
    """Generates a PDF resume from the LaTeX template and AI-refined content."""
    company_name = job_data.get("company", "Unknown_Company")
    job_title = job_data.get("title", "Unknown_Role")

    company_slug = sanitize_filename(company_name)
    role_slug = sanitize_filename(job_title)

    base_filename = f"ShardulSawant_{role_slug}"
    final_tex_dir = os.path.join(OUTPUT_TEX_DIR, company_slug)
    final_pdf_dir = os.path.join(OUTPUT_PDF_DIR, company_slug)
    final_tex_path = os.path.join(final_tex_dir, f"{base_filename}.tex")
    final_pdf_path = os.path.join(final_pdf_dir, f"{base_filename}.pdf")

    os.makedirs(final_tex_dir, exist_ok=True)
    os.makedirs(final_pdf_dir, exist_ok=True)

    new_tex_content = LATEX_TEMPLATE
    ai_analysis = job_data.get("analysis", {})
    for key, value in ai_analysis.items():
        if isinstance(value, str):
            placeholder = f"%%{key}%%"
            new_tex_content = new_tex_content.replace(placeholder, value)

    temp_base_name = "temp_resume"
    temp_tex_file = f"{temp_base_name}.tex"
    with open(temp_tex_file, "w") as f:
        f.write(new_tex_content)

    try:
        subprocess.run(
            ['pdflatex', '-interaction=nonstopmode', temp_tex_file],
            check=True,
            capture_output=True,
            text=True
        )
        
        temp_pdf_file = f"{temp_base_name}.pdf"
        if os.path.exists(temp_pdf_file):
            shutil.move(temp_pdf_file, final_pdf_path)
            shutil.move(temp_tex_file, final_tex_path)
            
            # Clean up auxiliary files
            for ext in ['.aux', '.log']:
                if os.path.exists(f"{temp_base_name}{ext}"):
                    os.remove(f"{temp_base_name}{ext}")
            
            print(f"Successfully generated PDF: {final_pdf_path}")
            return final_pdf_path
        else:
            print(f"Error: PDF generation failed for {job_title}. PDF not found.")
            return None

    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"Error during LaTeX compilation for {job_title}: {e}")
        if isinstance(e, subprocess.CalledProcessError):
            print("pdflatex stdout:", e.stdout)
            print("pdflatex stderr:", e.stderr)
        return None


def write_html_dashboard(analyzed_jobs: list):
    """Generates an HTML dashboard of relevant jobs."""
    if not analyzed_jobs:
        print("No relevant jobs to generate a dashboard for.")
        return

    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Job Co-pilot Dashboard</title>
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-gray-100 font-sans p-8">
        <div class="max-w-4xl mx-auto">
            <h1 class="text-3xl font-bold text-center mb-2">Job Co-pilot Dashboard</h1>
            <p class="text-center text-gray-500 mb-8">Generated on: {date}</p>
    """.format(date=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    for job in analyzed_jobs:
        analysis = job.get('analysis', {})
        html_content += f"""
            <div class="bg-white p-6 rounded-lg shadow-md mb-6">
                <h2 class="text-2xl font-semibold">{job.get('title', 'N/A')}</h2>
                <p class="text-gray-700 mb-2">{job.get('company', 'N/A')}</p>
                <p class="text-sm italic text-blue-600 mb-4">AI Justification: {analysis.get('justification', 'N/A')}</p>
                <div class="flex space-x-4">
                    <a href="{job.get('url', '#')}" target="_blank" class="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded">
                        Apply Now
                    </a>
                    <a href="{job.get('final_pdf_path', '#')}" target="_blank" class="bg-green-500 hover:bg-green-700 text-white font-bold py-2 px-4 rounded">
                        Download Tailored PDF
                    </a>
                </div>
            </div>
        """

    html_content += """
        </div>
    </body>
    </html>
    """

    os.makedirs(os.path.dirname(OUTPUT_HTML_FILE), exist_ok=True)
    with open(OUTPUT_HTML_FILE, "w") as f:
        f.write(html_content)
    print(f"Dashboard successfully created at {OUTPUT_HTML_FILE}")


# --- Main Execution ---

if __name__ == "__main__":
    print("Starting Job Co-pilot...")
    
    # In a real scenario, you might pass JOB_URLS here
    all_jobs = scrape_jobs_from_all_sites() 
    
    print(f"Scraped {len(all_jobs)} jobs. Now analyzing for relevance...")
    
    relevant_jobs = []
    for i, job in enumerate(all_jobs):
        print(f"({i+1}/{len(all_jobs)}) Analyzing: {job.get('title', 'N/A')} at {job.get('company', 'N/A')}")
        
        analysis = get_ai_refinement(job)
        
        if analysis and analysis.get('is_relevant'):
            job_data = job.copy()
            job_data['analysis'] = analysis
            
            pdf_path = generate_pdf_resume(job_data)
            
            if pdf_path:
                job_data['final_pdf_path'] = pdf_path
                relevant_jobs.append(job_data)
        else:
            print(f"  -> Skipping '{job.get('title')}' - Marked as not relevant by AI.")

    print(f"\nFound {len(relevant_jobs)} relevant jobs.")
    
    if relevant_jobs:
        write_html_dashboard(relevant_jobs)
        
    print("\nJob Co-pilot run finished.")