import sys
import re
import requests

MAILMAP_URL = "https://raw.githubusercontent.com/ceph/ceph/main/.mailmap"

def load_mailmap(url=MAILMAP_URL):
    if url.startswith("http"):
        resp = requests.get(url)
        if resp.status_code != 200:
            sys.exit(f"Failed to fetch .mailmap ({resp.status_code})")
        lines = resp.text.splitlines()
    else:
        with open(url, "r", encoding="utf-8") as f:
            lines = f.readlines()

    mapping = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.findall(r"([^<]+)<([^>]+)>", line)
        if match:
            name = match[0][0].strip()
            email = match[0][1].strip()
            mapping.append((name, email))
    return mapping

def find_reviewers(names):
    mailmap = load_mailmap()
    seen_emails = set()
    results = []
    for name in names:
        n = name.lower()
        for uname, email in mailmap:
            if n in uname.lower() and email not in seen_emails:
                results.append((uname, email))
                seen_emails.add(email)
                break  
    return results
