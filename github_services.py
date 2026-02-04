import os
import requests
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')
BASE_URL = "https://api.github.com"

def get_github_user(username):
    """
    Fetches user data from GitHub API.
    Returns a dictionary with data or error info.
    """
    headers = {
        "Accept": "application/vnd.github.v3+json"
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"token {GITHUB_TOKEN}"

    try:
        response = requests.get(f"{BASE_URL}/users/{username}", headers=headers)
        
        if response.status_code == 200:
            return {"data": response.json(), "error": None}
        elif response.status_code == 404:
            return {"data": None, "error": "User not found"}
        elif response.status_code == 403:
            return {"data": None, "error": "API rate limit exceeded"}
        else:
            return {"data": None, "error": f"GitHub API error: {response.status_code}"}
            
    except requests.exceptions.RequestException as e:
        return {"data": None, "error": f"Network error: {str(e)}"}
