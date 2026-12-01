from flask import Flask, request, redirect, session, render_template_string

app = Flask(__name__)
app.secret_key = "change-me-in-production"


INDEX_HTML = """
<!doctype html>
<title>Session demo – hello9</title>
<h1>Login with a name (fake login)</h1>

{% if name %}
  <p>You are currently logged in as: <strong>{{ name }}</strong></p>
  <p><a href="/profile">Go to profile page</a></p>
  <p><a href="/logout">Log out</a></p>
{% else %}
  <p>You are not logged in.</p>
{% endif %}

<form method="post">
    <label for="name">Name:</label>
    <input name="name" id="name" required>
    <button type="submit">Log in (store in session)</button>
</form>
"""

PROFILE_HTML = """
<!doctype html>
<title>Session demo – hello9</title>
{% if name %}
  <h1>Welcome, {{ name }}!</h1>
  <p>This is your profile page. Your name is stored in the session.</p>
  <p><a href="/">Back to home</a></p>
  <p><a href="/logout">Log out</a></p>
{% else %}
  <h1>You are not logged in.</h1>
  <p><a href="/">Go to login page</a></p>
{% endif %}
"""


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        session["name"] = request.form.get("name", "").strip()
        # Redirect to /profile using a hard-coded path
        return redirect("/profile")

    name = session.get("name")
    return render_template_string(INDEX_HTML, name=name)


@app.route("/profile")
def profile():
    name = session.get("name")
    return render_template_string(PROFILE_HTML, name=name)


@app.route("/logout")
def logout():
    # Remove only the 'name' key from the session
    session.pop("name", None)
    # Redirect back to home using a hard-coded path
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)

