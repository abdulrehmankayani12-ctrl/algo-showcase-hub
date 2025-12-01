# Algo-Showcase Hub

A full-stack web application built with Flask that allows users to showcase their projects, featuring advanced CS50 concepts including custom sorting algorithms and Trie-based autocomplete search.

## Features

### Core Functionality
- **User Authentication**: Secure registration and login system with password hashing
- **Project Management**: Users can create, edit, and delete their own projects
- **Public Gallery**: Browse all projects from all users
- **Upvoting System**: Interactive upvote feature for projects

### CS50 Challenges Implemented

#### Challenge 1: Algo-Sorter
- Custom sorting implementation using **Merge Sort** algorithm
- Sort projects by:
  - Most Upvotes (descending)
  - Newest First (by ID, descending)
  - Alphabetically (A-Z)
- **No SQL `ORDER BY`** used - all sorting done in Python

#### Challenge 2: Auto-Complete Search
- **Trie data structure** implementation for efficient prefix matching
- Real-time search suggestions as users type
- **No SQL `LIKE`** queries used
- JavaScript integration for smooth UX

## Technology Stack

- **Backend**: Python 3, Flask
- **Database**: SQLite with CS50 library
- **Frontend**: HTML5, CSS3, JavaScript
- **Security**: Werkzeug password hashing
- **Session Management**: Flask-Session

## Project Structure

```
algo-showcase-hub/
├── app.py                 # Main Flask application
├── projects.db            # SQLite database (created on first run)
├── schema.sql             # Database schema
├── README.md              # This file
├── requirements.txt       # Python dependencies
├── static/
│   └── styles.css        # CSS stylesheet
└── templates/
    ├── layout.html       # Base template
    ├── index.html        # Homepage
    ├── register.html     # Registration page
    ├── login.html        # Login page
    ├── add.html          # Add project page
    ├── edit.html         # Edit project page
    ├── my_projects.html  # User's projects page
    └── error.html        # Error page
```

## Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Step 1: Clone or Download the Project
```bash
# Create project directory
mkdir algo-showcase-hub
cd algo-showcase-hub
```

### Step 2: Install Dependencies
```bash
pip install flask
pip install flask-session
pip install cs50
```

Or create a `requirements.txt` file with:
```
Flask==3.0.0
Flask-Session==0.5.0
cs50==9.3.0
```

Then install:
```bash
pip install -r requirements.txt
```

### Step 3: Set Up the Database
```bash
# Create the database
sqlite3 projects.db < schema.sql
```

Or you can create it manually:
```bash
sqlite3 projects.db
```

Then paste the contents of `schema.sql` and press Enter.

### Step 4: Create Required Directories
```bash
mkdir templates
mkdir static
mkdir flask_session
```

## Running the Application

### Start the Flask Server
```bash
python app.py
```

Or with Flask CLI:
```bash
flask run
```

### Access the Application
Open your web browser and navigate to:
```
http://127.0.0.1:5000
```

## Usage Guide

### 1. Register an Account
- Click "Register" in the navigation
- Enter a unique username and password
- Passwords are automatically hashed before storage

### 2. Add Projects
- Log in to your account
- Click "Add Project"
- Fill in project title, description, and optional GitHub/demo link
- Submit to publish

### 3. Browse Projects
- Visit the homepage to see all projects
- Use sorting buttons to organize by:
  - Newest
  - Most Upvotes
  - Alphabetical (A-Z)

### 4. Search Projects
- Type in the search bar at the top
- See real-time autocomplete suggestions
- Click a suggestion to select it

### 5. Upvote Projects
- Click the upvote button (⬆️) on any project
- Watch the count increment
- Button temporarily disables to prevent spam

### 6. Manage Your Projects
- Go to "My Projects"
- Edit or delete your own projects
- View your upvote counts

## Algorithm Implementations

### Merge Sort (Challenge 1)
Located in `app.py`, the `merge_sort()` function implements the divide-and-conquer sorting algorithm:

```python
def merge_sort(arr, key, reverse=False):
    """
    Merge Sort implementation
    Time Complexity: O(n log n)
    Space Complexity: O(n)
    """
    # Divides array in half recursively
    # Merges sorted halves back together
    # Supports ascending/descending order
```

**Why Merge Sort?**
- Guaranteed O(n log n) time complexity
- Stable sorting (maintains relative order)
- Works well with any data type

### Trie Data Structure (Challenge 2)
The `Trie` and `TrieNode` classes implement prefix tree for fast string matching:

```python
class Trie:
    def insert(self, word):
        # Adds word character by character
    
    def search_prefix(self, prefix):
        # Returns all words starting with prefix
        # Time Complexity: O(p + m) where p=prefix length, m=matches
```

**Why Trie?**
- O(1) lookup per character
- Efficient for autocomplete
- Memory-efficient for shared prefixes

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);
```

### Projects Table
```sql
CREATE TABLE projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    project_link TEXT,
    upvotes_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

## Security Features

1. **Password Hashing**: Uses Werkzeug's `generate_password_hash()` with PBKDF2
2. **Session Management**: Server-side sessions with Flask-Session
3. **SQL Injection Prevention**: CS50 library's parameterized queries
4. **Authentication Required**: Login decorator protects sensitive routes
5. **Authorization**: Users can only edit/delete their own projects

## API Endpoints

| Method | Route | Description | Auth Required |
|--------|-------|-------------|---------------|
| GET | `/` | Homepage with all projects | No |
| GET/POST | `/register` | User registration | No |
| GET/POST | `/login` | User login | No |
| GET | `/logout` | User logout | Yes |
| GET/POST | `/add` | Add new project | Yes |
| GET | `/my_projects` | View user's projects | Yes |
| GET/POST | `/edit/<id>` | Edit project | Yes |
| GET | `/delete/<id>` | Delete project | Yes |
| POST | `/upvote/<id>` | Upvote a project | No |
| GET | `/search_autocomplete` | Get search suggestions | No |

## Troubleshooting

### Database Issues
If you get a "no such table" error:
```bash
sqlite3 projects.db < schema.sql
```

### Import Errors
Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Port Already in Use
Change the port in `app.py`:
```python
if __name__ == "__main__":
    app.run(debug=True, port=5001)
```

### Session Errors
Create the flask_session directory:
```bash
mkdir flask_session
```

## Future Enhancements

- Comments on projects
- User profiles with avatars
- Project categories/tags
- Follow other users
- Project search by description
- Email verification
- Password reset functionality
- Rate limiting on upvotes
- Project images/screenshots
- Export projects to PDF

## Credits

Built as part of CS50 internship project requirements, demonstrating:
- Full-stack web development
- Database design and management
- Algorithm implementation (Merge Sort)
- Data structure implementation (Trie)
- Secure authentication
- RESTful API design
- Responsive UI/UX

## License

This project is created for educational purposes as part of the CS50 curriculum.

---

**Happy Coding! 🚀**