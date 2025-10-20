import sys
import requests
import pyperclip
import os

import mailmap

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

def get_pr_reviewers(pr_number):
    owner, repo = "ceph", "ceph"
    reviews_api = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/reviews"

    headers = {
        "Accept": "application/vnd.github+json",
        **({"Authorization": f"token {GITHUB_TOKEN}"} if GITHUB_TOKEN else {}),
    }

    response = requests.get(reviews_api, headers=headers)
    if response.status_code != 200:
        sys.exit(f"Failed to fetch reviews: {response.status_code}")

    reviews = response.json()
    reviewers = set()
    for review in reviews:
        user = review.get("user")
        if not user:
            continue
        username = user.get("login")
        user_resp = requests.get(user["url"], headers=headers)
        if user_resp.status_code == 200:
            full_name = user_resp.json().get("name") or username
        else:
            full_name = username
        reviewers.add(full_name)
    return reviewers

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 get_reviewers.py <PR_NUMBER>")
        sys.exit(1)

    reviewers = get_pr_reviewers(sys.argv[1])
    reviewer_map = mailmap.find_reviewers(reviewers)

    print(f"\nFull name of the reviewers found: {', '.join(reviewers)}\n")

    if not reviewers:
        print("No matches found in .mailmap.")
        sys.exit(1)

    reviewed_by_lines = "\n".join(
        f"Reviewed-by: {name} <{email}>" for name, email in reviewer_map
    )
    print(reviewed_by_lines)
    pyperclip.copy(reviewed_by_lines)
    print("\nReviewed-by text copied to clipboard! Paste it on the Merge Comment box.")

if __name__ == "__main__":
    main()
