from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "habittracker_secret_key"

# --- temporary in-memory data ---
users = {"testuser": "password123"}

habits = [
    {"id": 1, "name": "Drink Water", "category": "Health", "date": "2025-10-21", "completed": False},
    {"id": 2, "name": "Study Python", "category": "Learning", "date": "2025-10-21", "completed": True},
]

# ------------------ LOGIN / LOGOUT / CREATE ACCOUNT ------------------

@app.route("/")
def home():
    if "user" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username in users and users[username] == password:
            session["user"] = username
            return redirect(url_for("dashboard"))
        else:
            return render_template("login.html", error="Invalid username or password")

    return render_template("login.html")

@app.route("/create_account", methods=["GET", "POST"])
def create_account():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        confirm = request.form["confirm"]

        if password != confirm:
            return render_template("create_account.html", error="Passwords do not match")
        if username in users:
            return render_template("create_account.html", error="Username already exists")

        users[username] = password
        return redirect(url_for("login"))

    return render_template("create_account.html")

@app.route("/logout")
def logout():
    session.clear()  # ✅ clears everything
    return redirect(url_for("login"))

# ------------------ DASHBOARD ------------------

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", habits=habits, username=session["user"])

# ------------------ HABIT ROUTES ------------------

@app.route("/add_edit_habit", methods=["GET", "POST"])
def add_edit_habit():
    if "user" not in session:
        return redirect(url_for("login"))

    habit_id = request.args.get("id", type=int)
    habit = next((h for h in habits if h["id"] == habit_id), None) if habit_id else None

    if request.method == "POST":
        name = request.form["name"]
        category = request.form["category"]
        date = request.form["date"]

        if habit:
            habit["name"] = name
            habit["category"] = category
            habit["date"] = date
        else:
            new_id = max([h["id"] for h in habits], default=0) + 1
            habits.append({
                "id": new_id,
                "name": name,
                "category": category,
                "date": date,
                "completed": False
            })
        return redirect(url_for("dashboard"))

    return render_template("add_edit_habit.html", habit=habit)

@app.route("/toggle_habit/<int:habit_id>", methods=["POST"])
def toggle_habit(habit_id):
    for h in habits:
        if h["id"] == habit_id:
            h["completed"] = not h["completed"]
            break
    return redirect(url_for("dashboard"))


@app.route("/delete_habit/<int:habit_id>")
def delete_habit(habit_id):
    global habits
    habits = [h for h in habits if h["id"] != habit_id]
    return redirect(url_for("dashboard"))

@app.route("/progress")
def progress():
    if "user" not in session:
        return redirect(url_for("login"))

    # Count completed habits per category
    categories = {}
    for h in habits:
        if h["completed"]:
            categories[h["category"]] = categories.get(h["category"], 0) + 1

    # Return data to progress.html
    return render_template("progress.html", categories=categories)


@app.route("/settings")
def settings():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("settings.html")

# ------------------ MAIN ------------------
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
