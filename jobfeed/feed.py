"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.casefold(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None


def _canonical_url(url):
    """Remove tracking query parameters so feed variants share one URL."""
    if not url:
        return ""
    parts = urlsplit(url.strip())
    query = [(key, value) for key, value in parse_qsl(parts.query, keep_blank_values=True)
             if not key.casefold().startswith("utm_")]
    return urlunsplit((parts.scheme.casefold(), parts.netloc.casefold(), parts.path.rstrip("/"),
                       urlencode(query, doseq=True), ""))

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (j["company"].strip().casefold(), j["title"].strip().casefold(),
             j["city"].strip().casefold(), _canonical_url(j.get("url", "")))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and title text, returning freshers by default."""
    city_filter = normalize_city(city).casefold() if city and city.strip() else None
    role_filter = role_contains.strip().casefold() if role_contains and role_contains.strip() else None

    results = []
    for job in dedupe(jobs):
        normalized_city = normalize_city(job["city"])
        if city_filter and normalized_city.casefold() != city_filter:
            continue
        if role_filter and role_filter not in job["title"].casefold():
            continue
        if fresher_only and not is_fresher(job):
            continue
        results.append(dict(job, city=normalized_city))
    return results
