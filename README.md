# GitHub User Explorer & Note-Taker

A lightweight Flask web application that allows recruiters to search for GitHub profiles and save private, context-aware notes about candidates using a local SQLite database.

## Features

- **GitHub Profile Search**: Fetches live data (Avatar, Bio, Repos, Followers) using the GitHub API.
- **User Authentication**: Secure Registration and Login system.
- **Private Notes**: Logged-in users can save private notes for any GitHub user.
- **User Isolation**: Notes are private to each recruiter (User A cannot see User B's notes).
- **Dashboard**: A personal dashboard to manage and review saved candidates.
- **Responsive Design**: Built with Bootstrap 5 for a clean, modern UI.

## Tech Stack

- **Backend**: Python 3.12+, Flask
- **Database**: SQLite (via Flask-SQLAlchemy)
- **Authentication**: Flask-Login
- **Frontend**: Jinja2 Templates, Bootstrap 5
- **API**: GitHub REST API

## Setup Instructions

### 1. Clone the Repository
```bash
git clone <repository-url>
cd github-explorer
```

### 2. Create a Virtual Environment
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the project root:
```ini
# .env
GITHUB_TOKEN=your_github_pat_here
SECRET_KEY=your_secret_key_here
```
> **Note**: You must generate a [GitHub Personal Access Token](https://github.com/settings/tokens) (Fine-grained or Classic) to avoid API rate limits.

### 5. Run the Application
```bash
flask run
```
Access the app at `http://127.0.0.1:5000`.

## Usage Guide

1. **Register**: Create a new account at `/register`.
2. **Search**: Enter a GitHub username (e.g., `octocat`) on the home page.
3. **Save Note**: If you found a candidate you like, add a private note and click "Save Note & Follow".
4. **Dashboard**: Visit `/dashboard` to view all your saved candidates.
5. **Delete**: You can unfollow/delete notes from the dashboard.

## Project Structure

```
github-explorer/
├── app.py                  # Main application routes and logic
├── models.py               # Database models (User, ProfileNote)
├── github_services.py      # GitHub API utility functions
├── templates/              # HTML Templates (Auth, Search, Dashboard)
├── instance/               # SQLite database location (auto-created)
└── .env                    # Environment config (not committed)
```

## License
MIT
