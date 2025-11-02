
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Define headers to mimic a real browser visit
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def _scrape_weworkremotely(url: str) -> list[dict]:
    """
    Scrapes job listings from a We Work Remotely URL.

    Args:
        url: The URL of the We Work Remotely page to scrape.

    Returns:
        A list of dictionaries, where each dictionary represents a job.
    """
    jobs = []
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()  # Raise an exception for bad status codes
        soup = BeautifulSoup(response.text, 'html.parser')

        # Find all job listing items. The selector targets list items with a 'feature' class
        # and then finds the anchor tag within it that links to a remote job.
        job_links = soup.select('li.feature a[href^="/remote-jobs/"]')

        for link in job_links:
            title_span = link.find('span', class_='title')
            company_span = link.find('span', class_='company')
            
            if title_span and company_span:
                job_title = title_span.get_text(strip=True)
                company_name = company_span.get_text(strip=True)
                job_page_url = urljoin(url, link['href'])

                print(f"  - Found job: {job_title} at {company_name}")

                try:
                    # Visit the individual job page to get the description
                    job_page_response = requests.get(job_page_url, headers=HEADERS)
                    job_page_response.raise_for_status()
                    job_soup = BeautifulSoup(job_page_response.text, 'html.parser')
                    
                    description_div = job_soup.find('div', id='job-description')
                    if description_div:
                        job_description = description_div.get_text(strip=True)
                        jobs.append({
                            "title": job_title,
                            "company": company_name,
                            "description": job_description,
                            "url": job_page_url
                        })
                    else:
                        print(f"    - Warning: Could not find job description for {job_title}")

                except requests.RequestException as e:
                    print(f"    - Error fetching job page {job_page_url}: {e}")

    except requests.RequestException as e:
        print(f"Error fetching main page {url}: {e}")

    return jobs

def _scrape_linkedin(url: str) -> list[dict]:
    """
    Placeholder function for scraping LinkedIn.
    LinkedIn uses JavaScript heavily, requiring more advanced tools.
    """
    print(f"Warning: Scraping LinkedIn ({url}) is not supported with simple requests.")
    print("         LinkedIn is a dynamic site and requires tools like Selenium or Playwright.")
    return []

def _scrape_indeed(url: str) -> list[dict]:
    """
    Placeholder function for scraping Indeed.
    Indeed uses JavaScript and anti-scraping measures, requiring more advanced tools.
    """
    print(f"Warning: Scraping Indeed ({url}) is not supported with simple requests.")
    print("         Indeed is a dynamic site and requires tools like Selenium or Playwright.")
    return []

def scrape_jobs_from_all_sites(job_urls: list[str] = None) -> list[dict]:
    """
    Main dispatcher function to scrape jobs from a list of URLs.

    Args:
        job_urls: A list of URLs to scrape.

    Returns:
        A list of all job dictionaries found across all sites.
    """
    if job_urls is None:
        job_urls = []
        
    all_jobs = []
    for url in job_urls:
        print(f"Scraping: {url}")
        try:
            if "weworkremotely.com" in url:
                found_jobs = _scrape_weworkremotely(url)
            elif "linkedin.com" in url:
                found_jobs = _scrape_linkedin(url)
            elif "indeed.com" in url:
                found_jobs = _scrape_indeed(url)
            else:
                print(f"Warning: No scraper available for the domain in {url}")
                found_jobs = []
            
            print(f"Found {len(found_jobs)} jobs on {url}")
            all_jobs.extend(found_jobs)

        except Exception as e:
            print(f"An unexpected error occurred while scraping {url}: {e}")
            
    return all_jobs

# Example of how to run this script independently for testing
if __name__ == '__main__':
    # This list would typically come from config.py
    test_urls = [
        "https://weworkremotely.com/remote-jobs/search?term=python",
        "https://www.linkedin.com/jobs/search/?keywords=python",
        "https://www.indeed.com/jobs?q=python"
    ]
    
    scraped_jobs = scrape_jobs_from_all_sites(test_urls)
    print(f"\nTotal jobs scraped: {len(scraped_jobs)}")
    
    # Print a sample of the results
    if scraped_jobs:
        print("\n--- Sample Job ---")
        print(f"Title: {scraped_jobs[0]['title']}")
        print(f"Company: {scraped_jobs[0]['company']}")
        print(f"URL: {scraped_jobs[0]['url']}")
        print(f"Description (first 100 chars): {scraped_jobs[0]['description'][:100]}...")
