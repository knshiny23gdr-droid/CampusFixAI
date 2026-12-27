import os
from flask import Flask, render_template_string, request, redirect, url_for
from database import (
    create_table,
    save_complaint,
    get_complaints,
    update_status,
    get_complaint_by_id,
)

app = Flask(__name__)
create_table()


# PRIORITY DETECTION
# This is a simple keyword-based rule system, not a trained AI model.
def detect_priority(description):
    text = description.lower()

    high_words = [
        "emergency", "danger", "fire", "shock",
        "accident", "unsafe", "urgent", "leak",
        "short circuit"
    ]

    medium_words = [
        "wifi", "wi-fi", "internet", "water",
        "electricity", "laboratory", "network"
    ]

    if any(word in text for word in high_words):
        return "High"
    if any(word in text for word in medium_words):
        return "Medium"
    return "Low"


# DUPLICATE CHECK: exact same category and description
def check_duplicate(description, problem):
    new_description = description.lower().strip()

    for complaint in get_complaints():
        old_description = complaint["description"].lower().strip()
        if complaint["problem"] == problem and old_description == new_description:
            return True

    return False


HOME_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>CampusFixAI</title>
    <style>
        body { font-family: Arial; background: #eef2ff; text-align: center; padding: 60px 20px; }
        .container { background: white; padding: 40px; border-radius: 18px; max-width: 650px; margin: auto; box-shadow: 0 5px 20px #ccc; }
        h1 { color: #4338ca; }
        p { color: #555; font-size: 18px; }
        .btn { display: inline-block; background: #4338ca; color: white; text-decoration: none; padding: 13px 24px; border-radius: 8px; margin: 10px; }
        .btn:hover { background: #312e81; }
    </style>
</head>
<body>
    <div class="container">
        <h1>CampusFixAI</h1>
        <h2>Smart Campus Problem Solving System</h2>
        <p>Your campus, your voice, our solution.</p>
        <a class="btn" href="{{ url_for('report') }}">Report a Problem</a>
        <a class="btn" href="{{ url_for('track') }}">Track My Complaint</a>
        <a class="btn" href="{{ url_for('admin') }}">Admin Dashboard</a>
    </div>
</body>
</html>
"""


REPORT_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Report a Problem</title>
    <style>
        body { font-family: Arial; background: #eef2ff; padding: 30px; }
        .container { background: white; max-width: 600px; margin: auto; padding: 28px; border-radius: 12px; }
        input, select, textarea { width: 100%; padding: 10px; margin: 8px 0 18px; box-sizing: border-box; }
        textarea { min-height: 110px; }
        button, .btn { background: #4338ca; color: white; border: 0; padding: 11px 18px; border-radius: 6px; cursor: pointer; text-decoration: none; }
    </style>
</head>
<body>
<div class="container">
    <h1>Report a Campus Problem</h1>
    <form action="{{ url_for('submit') }}" method="POST">
        <label>Student Name:</label>
        <input type="text" name="name" required maxlength="80">

        <label>Problem:</label>
        <select name="problem" required>
            <option value="Water Problem">Water Problem</option>
            <option value="Electricity Problem">Electricity Problem</option>
            <option value="Wi-Fi Problem">Wi-Fi Problem</option>
            <option value="Cleanliness">Cleanliness</option>
            <option value="Other">Other</option>
        </select>

        <label>Description:</label>
        <textarea name="description" required maxlength="1000"></textarea>

        <button type="submit">Submit Report</button>
        <a class="btn" href="{{ url_for('home') }}">Home</a>
    </form>
</div>
</body>
</html>
"""


RESULT_PAGE = """
<!DOCTYPE html>
<html>
<head><title>Complaint Result</title></head>
<body style="font-family:Arial;background:#eef2ff;padding:30px;">
<div style="background:white;max-width:650px;margin:auto;padding:28px;border-radius:12px;">
    <h1>{{ heading }}</h1>
    <p>{{ message }}</p>
    {% if complaint %}
        <h3>Report Details</h3>
        <p><b>Complaint ID:</b> {{ complaint['id'] }}</p>
        <p><b>Student:</b> {{ complaint['name'] }}</p>
        <p><b>Problem:</b> {{ complaint['problem'] }}</p>
        <p><b>Description:</b> {{ complaint['description'] }}</p>
        <p><b>Status:</b> {{ complaint['status'] }}</p>
        <p><b>Priority:</b> {{ complaint['priority'] }}</p>
    {% endif %}
    <p><a href="{{ url_for('home') }}">Home</a> |
       <a href="{{ url_for('report') }}">Report another problem</a> |
       <a href="{{ url_for('admin') }}">Admin Dashboard</a></p>
</div>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HOME_PAGE)


@app.route("/report")
def report():
    return render_template_string(REPORT_PAGE)


@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("name", "").strip()
    problem = request.form.get("problem", "").strip()
    description = request.form.get("description", "").strip()

    allowed_problems = {
        "Water Problem", "Electricity Problem", "Wi-Fi Problem",
        "Cleanliness", "Other"
    }

    if not name or not description or problem not in allowed_problems:
        return "Please enter a valid name, problem category, and description.", 400

    if check_duplicate(description, problem):
        return render_template_string(
            RESULT_PAGE,
            heading="Duplicate Complaint Detected",
            message="The same complaint category and description have already been submitted.",
            complaint=None,
        )

    priority = detect_priority(description)
    complaint_id = save_complaint(name, problem, description, priority)
    complaint = get_complaint_by_id(complaint_id)

    return render_template_string(
        RESULT_PAGE,
        heading="Report Submitted Successfully!",
        message="Please save your complaint ID so you can track its status.",
        complaint=complaint,
    )


@app.route("/admin")
def admin():
    complaints = get_complaints()

    # Counts always show all complaints, not just filtered results.
    total = len(complaints)
    pending = sum(1 for c in complaints if c["status"] == "Pending")
    in_progress = sum(1 for c in complaints if c["status"] == "In Progress")
    resolved = sum(1 for c in complaints if c["status"] == "Resolved")

    selected_problem = request.args.get("problem_filter", "All")
    search_query = request.args.get("search", "").strip().lower()

    filtered = complaints

    if selected_problem != "All":
        filtered = [c for c in filtered if c["problem"] == selected_problem]

    if search_query:
        filtered = [
            c for c in filtered
            if search_query in c["name"].lower()
            or search_query == str(c["id"])
        ]

    return render_template_string(
        """
        <!DOCTYPE html>
        <html>
        <head>
            <title>CampusFixAI Admin</title>
            <style>
                body { font-family: Arial; background: #eef2ff; padding: 25px; }
                .cards { display: flex; gap: 15px; flex-wrap: wrap; }
                .card { background: white; padding: 18px; border-radius: 10px; min-width: 115px; }
                .tools { background: white; padding: 16px; border-radius: 10px; margin-top: 20px; }
                table { width: 100%; background: white; border-collapse: collapse; margin-top: 20px; }
                th, td { padding: 10px; border: 1px solid #ddd; text-align: left; }
                th { background: #273c75; color: white; }
                button { background: #4338ca; color: white; border: 0; padding: 8px 12px; border-radius: 5px; cursor: pointer; }
                select, input { padding: 8px; border-radius: 5px; margin: 5px; }
                .high { color: red; font-weight: bold; }
                .medium { color: #d97706; font-weight: bold; }
                .low { color: green; font-weight: bold; }
                .table-wrap { overflow-x: auto; }
            </style>
        </head>
        <body>
            <h1>CampusFixAI Admin Dashboard</h1>
            <div class="cards">
                <div class="card">Total: {{ total }}</div>
                <div class="card">Pending: {{ pending }}</div>
                <div class="card">In Progress: {{ in_progress }}</div>
                <div class="card">Resolved: {{ resolved }}</div>
            </div>

            <h2>Student Complaints</h2>
            <div class="tools">
                <form action="{{ url_for('admin') }}" method="GET">
                    <label>Filter by Problem:</label>
                    <select name="problem_filter">
                        {% for category in categories %}
                            <option value="{{ category }}" {% if selected_problem == category %}selected{% endif %}>
                                {{ "All Problems" if category == "All" else category }}
                            </option>
                        {% endfor %}
                    </select>
                    <br>
                    <label>Search by student name or complaint ID:</label>
                    <input type="text" name="search" placeholder="Enter name or ID" value="{{ search_query }}">
                    <button type="submit">Apply</button>
                    <a href="{{ url_for('admin') }}">Reset</a>
                </form>
            </div>

            <div class="table-wrap">
            <table>
                <tr>
                    <th>ID</th><th>Student</th><th>Problem</th>
                    <th>Description</th><th>Priority</th><th>Update Status</th>
                </tr>
                {% for c in filtered %}
                <tr>
                    <td>{{ c['id'] }}</td>
                    <td>{{ c['name'] }}</td>
                    <td>{{ c['problem'] }}</td>
                    <td>{{ c['description'] }}</td>
                    <td class="{{ c['priority']|lower }}">{{ c['priority'] }}</td>
                    <td>
                        <form action="{{ url_for('change_status') }}" method="POST">
                            <input type="hidden" name="complaint_id" value="{{ c['id'] }}">
                            <select name="status">
                                {% for status in statuses %}
                                    <option value="{{ status }}" {% if c['status'] == status %}selected{% endif %}>{{ status }}</option>
                                {% endfor %}
                            </select>
                            <button type="submit">Update</button>
                        </form>
                    </td>
                </tr>
                {% else %}
                <tr><td colspan="6">No complaints found.</td></tr>
                {% endfor %}
            </table>
            </div>
            <p><a href="{{ url_for('home') }}">Go Home</a></p>
        </body>
        </html>
        """,
        total=total,
        pending=pending,
        in_progress=in_progress,
        resolved=resolved,
        selected_problem=selected_problem,
        search_query=search_query,
        filtered=filtered,
        categories=[
            "All", "Water Problem", "Electricity Problem",
            "Wi-Fi Problem", "Cleanliness", "Other"
        ],
        statuses=["Pending", "In Progress", "Resolved"],
    )


@app.route("/update_status", methods=["POST"])
def change_status():
    complaint_id = request.form.get("complaint_id", "")
    status = request.form.get("status", "")
    allowed_statuses = ["Pending", "In Progress", "Resolved"]

    if status not in allowed_statuses:
        return "Invalid status.", 400

    complaint = get_complaint_by_id(complaint_id)
    if complaint is None:
        return "Complaint not found.", 404

    update_status(complaint_id, status)
    return redirect(url_for("admin"))


@app.route("/track", methods=["GET", "POST"])
def track():
    if request.method == "POST":
        complaint_id = request.form.get("complaint_id", "").strip()
        complaint = get_complaint_by_id(complaint_id)

        if complaint is None:
            return render_template_string(
                """
                <h2>Complaint Not Found!</h2>
                <p>Please check the ID and try again.</p>
                <a href="{{ url_for('track') }}">Try Again</a>
                """,
            )

        return render_template_string(
            RESULT_PAGE,
            heading="Complaint Tracking",
            message="Here is the latest status of your complaint.",
            complaint=complaint,
        )

    return """
    <!DOCTYPE html>
    <html>
    <head><title>Track Complaint</title></head>
    <body style="font-family:Arial;background:#eef2ff;padding:30px;">
        <div style="background:white;max-width:500px;margin:auto;padding:25px;border-radius:12px;">
            <h1>Track Your Complaint</h1>
            <form method="POST">
                <label>Enter Complaint ID:</label>
                <input type="number" name="complaint_id" min="1" required>
                <button type="submit">Track</button>
            </form>
            <p><a href="/">Home</a></p>
        </div>
    </body>
    </html>
    """


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
