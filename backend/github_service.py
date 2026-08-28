import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

GITHUB_API = "https://api.github.com"


def get_headers():
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    return headers


def parse_pr_url(pr_url):
    """
    Converts:

    https://github.com/owner/repository/pull/25

    into:

    owner
    repository
    25
    """

    pattern = r"github\.com/([^/]+)/([^/]+)/pull/(\d+)"

    match = re.search(pattern, pr_url)

    if not match:
        raise ValueError("Invalid GitHub Pull Request URL")

    owner = match.group(1)
    repo = match.group(2)
    pr_number = int(match.group(3))

    return owner, repo, pr_number


def get_pr_details(owner, repo, pr_number):

    url = f"{GITHUB_API}/repos/{owner}/{repo}/pulls/{pr_number}"

    response = requests.get(
        url,
        headers=get_headers(),
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def get_pr_files(owner, repo, pr_number):

    url = (
        f"{GITHUB_API}/repos/{owner}/{repo}"
        f"/pulls/{pr_number}/files"
    )

    response = requests.get(
        url,
        headers=get_headers(),
        params={
            "per_page": 100
        },
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def fetch_pull_request(pr_url):

    owner, repo, pr_number = parse_pr_url(pr_url)

    pr_details = get_pr_details(
        owner,
        repo,
        pr_number
    )

    files = get_pr_files(
        owner,
        repo,
        pr_number
    )

    return {
        "owner": owner,
        "repo": repo,
        "pr_number": pr_number,
        "title": pr_details.get("title"),
        "description": pr_details.get("body"),
        "author": pr_details.get("user", {}).get("login"),
        "state": pr_details.get("state"),
        "html_url": pr_details.get("html_url"),
        "files": files
    }