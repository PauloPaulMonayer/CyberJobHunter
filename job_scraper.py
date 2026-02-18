"""
Cyber Job Scraper - Searches multiple job sites for cybersecurity positions in Israel.
Supports: LinkedIn, AllJobs, Indeed, Google Jobs
"""

import requests
from bs4 import BeautifulSoup
import re
import json
import time
import hashlib
from urllib.parse import quote_plus, urljoin
from datetime import datetime
from typing import List, Dict, Set, Optional


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9,he;q=0.8",
}

# Search keywords for cybersecurity roles
SEARCH_KEYWORDS = [
    "SOC Analyst",
    "Security Analyst",
    "Cyber Security Analyst",
    "Threat Analyst",
    "Incident Response Analyst",
    "Security Operations",
    "SIEM Analyst",
    "Threat Detection",
    "Blue Team",
    "Security Engineer Junior",
    "Cloud Security Analyst",
]

LOCATION_KEYWORDS = ["תל אביב", "מרכז", "Tel Aviv", "Central Israel", "Ramat Gan", "Herzliya", "Petah Tikva"]


def generate_job_id(title: str, company: str, url: str) -> str:
    """Generate a unique ID for a job to track duplicates."""
    raw = f"{title}_{company}_{url}".lower().strip()
    return hashlib.md5(raw.encode()).hexdigest()[:12]


def search_google_jobs(keyword: str, seen_ids: set) -> List[Dict]:
    """Search Google for job listings."""
    jobs = []
    query = quote_plus(f"{keyword} jobs Israel central דרושים מרכז")
    url = f"https://www.google.com/search?q={query}&ibp=htl;jobs"

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, "html.parser")

        # Google Jobs structured data
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(script.string)
                if isinstance(data, list):
                    for item in data:
                        if item.get("@type") == "JobPosting":
                            job = parse_google_job(item)
                            if job and job["id"] not in seen_ids:
                                seen_ids.add(job["id"])
                                jobs.append(job)
                elif isinstance(data, dict) and data.get("@type") == "JobPosting":
                    job = parse_google_job(data)
                    if job and job["id"] not in seen_ids:
                        seen_ids.add(job["id"])
                        jobs.append(job)
            except json.JSONDecodeError:
                continue
    except Exception as e:
        print(f"Google Jobs error for '{keyword}': {e}")

    return jobs


def parse_google_job(data: Dict) -> Optional[Dict]:
    """Parse a Google Jobs structured data item."""
    title = data.get("title", "")
    company = ""
    if isinstance(data.get("hiringOrganization"), dict):
        company = data["hiringOrganization"].get("name", "")

    location = ""
    if isinstance(data.get("jobLocation"), list) and data["jobLocation"]:
        loc = data["jobLocation"][0]
        if isinstance(loc, dict) and isinstance(loc.get("address"), dict):
            location = loc["address"].get("addressLocality", "")
    elif isinstance(data.get("jobLocation"), dict):
        loc = data["jobLocation"]
        if isinstance(loc.get("address"), dict):
            location = loc["address"].get("addressLocality", "")

    url = data.get("url", "")
    date = data.get("datePosted", "")

    if not title:
        return None

    job_id = generate_job_id(title, company, url)
    return {
        "id": job_id,
        "title": title,
        "company": company,
        "location": location,
        "url": url,
        "date": date,
        "source": "Google Jobs",
    }


def search_linkedin_jobs(keyword: str, seen_ids: set) -> List[Dict]:
    """Search LinkedIn for job listings."""
    jobs = []
    query = quote_plus(f"{keyword}")
    url = f"https://www.linkedin.com/jobs/search/?keywords={query}&location=Israel&f_TPR=r86400"

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, "html.parser")

        for card in soup.find_all("div", class_=re.compile("base-card|job-search-card")):
            title_el = card.find(["h3", "h4"], class_=re.compile("base-search-card__title|title"))
            company_el = card.find(["h4", "a"], class_=re.compile("base-search-card__subtitle|company"))
            location_el = card.find("span", class_=re.compile("job-search-card__location|location"))
            link_el = card.find("a", href=True)

            title = title_el.get_text(strip=True) if title_el else ""
            company = company_el.get_text(strip=True) if company_el else ""
            location = location_el.get_text(strip=True) if location_el else ""
            link = link_el["href"] if link_el else ""

            if not title:
                continue

            # Filter for central Israel
            if not is_central_israel(location):
                continue

            job_id = generate_job_id(title, company, link)
            if job_id not in seen_ids:
                seen_ids.add(job_id)
                jobs.append({
                    "id": job_id,
                    "title": title,
                    "company": company,
                    "location": location,
                    "url": link,
                    "date": "",
                    "source": "LinkedIn",
                })
    except Exception as e:
        print(f"LinkedIn error for '{keyword}': {e}")

    return jobs


def search_indeed_jobs(keyword: str, seen_ids: set) -> List[Dict]:
    """Search Indeed for job listings."""
    jobs = []
    query = quote_plus(keyword)
    url = f"https://il.indeed.com/jobs?q={query}&l=מרכז&fromage=1"

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, "html.parser")

        for card in soup.find_all("div", class_=re.compile("job_seen_beacon|cardOutline|result")):
            title_el = card.find(["h2", "a"], class_=re.compile("jobTitle|title"))
            company_el = card.find("span", class_=re.compile("company|companyName"))
            location_el = card.find("div", class_=re.compile("companyLocation"))
            link_el = card.find("a", href=True)

            title = title_el.get_text(strip=True) if title_el else ""
            company = company_el.get_text(strip=True) if company_el else ""
            location = location_el.get_text(strip=True) if location_el else ""

            href = link_el["href"] if link_el else ""
            if href and not href.startswith("http"):
                href = f"https://il.indeed.com{href}"

            if not title:
                continue

            job_id = generate_job_id(title, company, href)
            if job_id not in seen_ids:
                seen_ids.add(job_id)
                jobs.append({
                    "id": job_id,
                    "title": title,
                    "company": company,
                    "location": location,
                    "url": href,
                    "date": "",
                    "source": "Indeed",
                })
    except Exception as e:
        print(f"Indeed error for '{keyword}': {e}")

    return jobs


def is_central_israel(location: str) -> bool:
    """Check if location is in central Israel."""
    if not location:
        return True  # Include if location unknown

    location_lower = location.lower()
    central_areas = [
        "tel aviv", "תל אביב", "ramat gan", "רמת גן",
        "herzliya", "הרצליה", "petah tikva", "פתח תקווה",
        "bnei brak", "בני ברק", "givatayim", "גבעתיים",
        "holon", "חולון", "bat yam", "בת ים",
        "rishon lezion", "ראשון לציון", "rehovot", "רחובות",
        "netanya", "נתניה", "kfar saba", "כפר סבא",
        "ra'anana", "רעננה", "modiin", "מודיעין",
        "central", "מרכז", "israel", "ישראל",
        "hod hasharon", "הוד השרון", "lod", "לוד",
        "airport city", "yokneam",  # tech hubs
    ]
    return any(area in location_lower for area in central_areas)


def is_cyber_relevant(title: str) -> bool:
    """Check if job title is cybersecurity relevant."""
    title_lower = title.lower()
    cyber_keywords = [
        "soc", "security", "cyber", "threat", "incident",
        "siem", "malware", "forensic", "penetration", "pentest",
        "vulnerability", "blue team", "red team", "detection",
        "infosec", "information security", "cloud security",
        "endpoint", "edr", "xdr", "mdr", "devsecops",
        "grc", "compliance", "risk", "analyst", "engineer",
        "אבטח", "סייבר", "אנליסט",
    ]
    return any(kw in title_lower for kw in cyber_keywords)


def load_seen_jobs(filepath: str) -> set:
    """Load previously seen job IDs."""
    try:
        with open(filepath, "r") as f:
            return set(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()


def save_seen_jobs(filepath: str, seen_ids: set):
    """Save seen job IDs to avoid duplicates."""
    # Keep only last 1000 entries to prevent file from growing too large
    ids_list = list(seen_ids)[-1000:]
    with open(filepath, "w") as f:
        json.dump(ids_list, f)


def search_all_jobs(seen_jobs_path: str = "seen_jobs.json") -> List[Dict]:
    """Search all job sites and return new listings."""
    seen_ids = load_seen_jobs(seen_jobs_path)
    all_jobs = []

    # Limit to top keywords to avoid too many requests
    top_keywords = [
        "SOC Analyst",
        "Security Analyst",
        "Cyber Security",
        "Threat Analyst",
        "Incident Response",
        "Security Operations",
        "SIEM",
        "Cloud Security",
    ]

    for keyword in top_keywords:
        print(f"🔍 Searching: {keyword}...")

        # Search each source
        jobs = search_linkedin_jobs(keyword, seen_ids)
        all_jobs.extend(jobs)
        time.sleep(1)  # Rate limiting

        jobs = search_indeed_jobs(keyword, seen_ids)
        all_jobs.extend(jobs)
        time.sleep(1)

        jobs = search_google_jobs(keyword, seen_ids)
        all_jobs.extend(jobs)
        time.sleep(1)

    # Filter for cyber relevance
    filtered = [j for j in all_jobs if is_cyber_relevant(j["title"])]

    # Save seen jobs
    save_seen_jobs(seen_jobs_path, seen_ids)

    print(f"\n✅ Found {len(filtered)} new cyber jobs (from {len(all_jobs)} total)")
    return filtered


if __name__ == "__main__":
    jobs = search_all_jobs()
    for job in jobs:
        print(f"\n{job['title']} @ {job['company']}")
        print(f"  📍 {job['location']} | 🌐 {job['source']}")
        print(f"  🔗 {job['url']}")
