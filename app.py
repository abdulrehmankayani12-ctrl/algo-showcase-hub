from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_session import Session
from cs50 import SQL
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps

app = Flask(__name__)

# Configure session to use filesystem
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///projects.db")

# Global Trie for autocomplete
trie = None


# Trie Node class for autocomplete search
class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end_of_word = False
        self.title = None  # Store the complete title at end nodes


class Trie:
    def __init__(self):
        self.root = TrieNode()
    
    def insert(self, word):
        """Insert a word into the trie"""
        node = self.root
        word_lower = word.lower()  # Case-insensitive search
        
        for char in word_lower:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        
        node.is_end_of_word = True
        node.title = word  # Store original title with proper casing
    
    def search_prefix(self, prefix):
        """Find all words that start with the given prefix"""
        node = self.root
        prefix_lower = prefix.lower()
        
        # Navigate to the prefix node
        for char in prefix_lower:
            if char not in node.children:
                return []
            node = node.children[char]
        
        # Collect all words from this node
        results = []
        self._collect_words(node, results)
        return results
    
    def _collect_words(self, node, results):
        """Helper function to collect all words from a node"""
        if node.is_end_of_word:
            results.append(node.title)
        
        for child in node.children.values():
            self._collect_words(child, results)


def initialize_trie():
    """Initialize the trie with all project titles from database"""
    global trie
    trie = Trie()
    
    projects = db.execute("SELECT title FROM projects")
    for project in projects:
        trie.insert(project["title"])


def login_required(f):
    """Decorator to require login for certain routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


# Sorting algorithms from CS50 Week 3
def merge_sort(arr, key, reverse=False):
    """
    Merge Sort implementation for sorting projects
    Time Complexity: O(n log n)
    """
    if len(arr) <= 1:
        return arr
    
    mid = len(arr) // 2
    left = merge_sort(arr[:mid], key, reverse)
    right = merge_sort(arr[mid:], key, reverse)
    
    return merge(left, right, key, reverse)


def merge(left, right, key, reverse):
    """Helper function to merge two sorted arrays"""
    result = []
    i = j = 0
    
    while i < len(left) and j < len(right):
        left_val = left[i].get(key, 0)
        right_val = right[j].get(key, 0)
        
        # Handle string comparison for alphabetical sorting
        if isinstance(left_val, str):
            left_val = left_val.lower()
            right_val = right_val.lower()
        
        if reverse:
            if left_val >= right_val:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        else:
            if left_val <= right_val:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
    
    result.extend(left[i:])
    result.extend(right[j:])
    return result


@app.route("/")
def index():
    """Homepage displaying all projects"""
    # Get sorting parameter
    sort_by = request.args.get("by", "newest")
    
    # Fetch all projects with user information
    projects = db.execute("""
        SELECT projects.*, users.username 
        FROM projects 
        JOIN users ON projects.user_id = users.id
    """)
    
    # Apply sorting using merge sort (CS50 Challenge 1)
    if sort_by == "votes":
        projects = merge_sort(projects, "upvotes_count", reverse=True)
    elif sort_by == "alphabetical":
        projects = merge_sort(projects, "title", reverse=False)
    elif sort_by == "newest":
        # Sort by id (descending) - newest first
        projects = merge_sort(projects, "id", reverse=True)
    
    return render_template("index.html", projects=projects, sort_by=sort_by)


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register a new user"""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")
        
        # Validate input
        if not username:
            return render_template("error.html", message="Username is required")
        if not password:
            return render_template("error.html", message="Password is required")
        if password != confirmation:
            return render_template("error.html", message="Passwords do not match")
        
        # Check if username already exists
        existing = db.execute("SELECT * FROM users WHERE username = ?", username)
        if existing:
            return render_template("error.html", message="Username already exists")
        
        # Hash password and insert user
        password_hash = generate_password_hash(password)
        db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", 
                   username, password_hash)
        
        return redirect(url_for("login"))
    
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log in an existing user"""
    # Clear any existing session
    session.clear()
    
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        # Validate input
        if not username:
            return render_template("error.html", message="Username is required")
        if not password:
            return render_template("error.html", message="Password is required")
        
        # Query database for user
        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        
        # Verify user exists and password is correct
        if len(rows) != 1 or not check_password_hash(rows[0]["password_hash"], password):
            return render_template("error.html", message="Invalid username and/or password")
        
        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]
        session["username"] = rows[0]["username"]
        
        return redirect(url_for("index"))
    
    return render_template("login.html")


@app.route("/logout")
def logout():
    """Log out the current user"""
    session.clear()
    return redirect(url_for("index"))


@app.route("/add", methods=["GET", "POST"])
@login_required
def add_project():
    """Add a new project"""
    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        project_link = request.form.get("project_link")
        
        # Validate input
        if not title:
            return render_template("error.html", message="Project title is required")
        if not description:
            return render_template("error.html", message="Project description is required")
        
        # Insert project into database
        db.execute("""
            INSERT INTO projects (user_id, title, description, project_link, upvotes_count) 
            VALUES (?, ?, ?, ?, 0)
        """, session["user_id"], title, description, project_link)
        
        # Add to trie for autocomplete
        trie.insert(title)
        
        return redirect(url_for("my_projects"))
    
    return render_template("add.html")


@app.route("/my_projects")
@login_required
def my_projects():
    """Display user's own projects"""
    projects = db.execute("""
        SELECT * FROM projects WHERE user_id = ?
    """, session["user_id"])
    
    return render_template("my_projects.html", projects=projects)


@app.route("/edit/<int:project_id>", methods=["GET", "POST"])
@login_required
def edit_project(project_id):
    """Edit an existing project"""
    # Verify the project belongs to the current user
    project = db.execute("SELECT * FROM projects WHERE id = ? AND user_id = ?", 
                         project_id, session["user_id"])
    
    if not project:
        return render_template("error.html", message="Project not found or access denied")
    
    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        project_link = request.form.get("project_link")
        
        if not title or not description:
            return render_template("error.html", message="Title and description are required")
        
        # Update project
        db.execute("""
            UPDATE projects 
            SET title = ?, description = ?, project_link = ? 
            WHERE id = ?
        """, title, description, project_link, project_id)
        
        # Rebuild trie to include updated title
        initialize_trie()
        
        return redirect(url_for("my_projects"))
    
    return render_template("edit.html", project=project[0])


@app.route("/delete/<int:project_id>")
@login_required
def delete_project(project_id):
    """Delete a project"""
    # Verify the project belongs to the current user
    project = db.execute("SELECT * FROM projects WHERE id = ? AND user_id = ?", 
                         project_id, session["user_id"])
    
    if not project:
        return render_template("error.html", message="Project not found or access denied")
    
    db.execute("DELETE FROM projects WHERE id = ?", project_id)
    
    # Rebuild trie after deletion
    initialize_trie()
    
    return redirect(url_for("my_projects"))


@app.route("/upvote/<int:project_id>", methods=["POST"])
def upvote(project_id):
    """Upvote a project"""
    db.execute("""
        UPDATE projects 
        SET upvotes_count = upvotes_count + 1 
        WHERE id = ?
    """, project_id)
    
    # Get updated upvote count
    project = db.execute("SELECT upvotes_count FROM projects WHERE id = ?", project_id)
    
    return jsonify({"success": True, "upvotes": project[0]["upvotes_count"]})


@app.route("/search_autocomplete")
def search_autocomplete():
    """
    Autocomplete search using Trie data structure (CS50 Challenge 2)
    Returns matching project titles based on prefix
    """
    query = request.args.get("q", "")
    
    if not query:
        return jsonify([])
    
    # Use Trie to find matching titles
    results = trie.search_prefix(query)
    
    # Limit results to 10 for better UX
    return jsonify(results[:10])


if __name__ == "__main__":
    # Initialize the Trie with existing project titles
    initialize_trie()
    app.run(debug=True)