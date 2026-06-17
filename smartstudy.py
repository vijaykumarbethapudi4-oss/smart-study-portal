from flask import Flask, render_template, request, redirect, session
import sqlite3
from openai import OpenAI

app = Flask(__name__)
app.secret_key = "secret123"

client = OpenAI(api_key="YOUR_API_KEY")

def connect_db():
    return sqlite3.connect("tasks.db")

# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect("/")

    error = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == password:
            session["user"] = username
            return redirect("/")
        else:
            error = "Invalid Login ❌"

    return render_template("login.html", error=error)

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

# ---------- HOME ----------
@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login")

    conn = connect_db()
    tasks = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()
    return render_template("index.html", tasks=tasks)

# ---------- ADD TASK ----------
@app.route("/add", methods=["POST"])
def add():
    if "user" not in session:
        return redirect("/login")

    subject = request.form.get("subject")
    topic = request.form.get("topic")
    deadline = request.form.get("deadline")
    branch = request.form.get("branch")

    conn = connect_db()
    conn.execute(
        "INSERT INTO tasks (subject, topic, deadline, branch, status) VALUES (?, ?, ?, ?, ?)",
        (subject, topic, deadline, branch, "pending")
    )
    conn.commit()
    conn.close()
    return redirect("/")

# ---------- COMPLETE ----------
@app.route("/complete/<int:id>")
def complete(id):
    conn = connect_db()
    conn.execute("UPDATE tasks SET status='completed' WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")
#correction
@app.route("/check_answer", methods=["POST"])
def check_answer():
    question = request.form["question"]
    answer = request.form["answer"]

    # Simple logic (or AI)
    if len(answer) > 10:   # basic check
        return "correct"
    return "wrong"


# ---------- DELETE ----------
@app.route("/delete/<int:id>")
def delete(id):
    conn = connect_db()
    conn.execute("DELETE FROM tasks WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")

# ---------- MATERIALS (AI) ----------
@app.route("/materials")
def materials():
    return render_template("materials.html")

@app.route("/explain", methods=["POST"])
def explain():
    topic = request.form["topic"]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Explain in simple student-friendly way"},
            {"role": "user", "content": topic}
        ]
    )

    return response.choices[0].message.content

# ---------- PLANNER ----------
@app.route("/planner")
def planner():
    conn = connect_db()
    tasks = conn.execute("SELECT subject, deadline FROM tasks").fetchall()
    conn.close()

    tasks = sorted(tasks, key=lambda x: x[1])
    return render_template("planner.html", tasks=tasks)

# ---------- MOCK TEST ----------
@app.route("/mocktest")
def mocktest():
    return render_template("mocktest.html")

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)