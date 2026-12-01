from flask import Flask, request, redirect, session, render_template_string

app = Flask(__name__)

# In a real app, keep this secret and do NOT commit it to version control.
app.secret_key = "change-me-in-production"


INDEX_HTML = """
<!doctype html>
<title>Session demo – hello8</title>
<h1>What is your name?</h1>
<form method="post">
    <label for="name">Name:</label>
    <input name="name" id="name" required>
    <button type="submit">Save in session</button>
</form>
{% if name %}
    <p>Currently stored in session: <strong>{{ name }}</strong></p>
    <p><a href="/hello">Go to greeting page</a></p>
{% endif %}
"""

HELLO_HTML = """
<!doctype html>
<title>Session demo – hello8</title>
{% if name %}
  <h1>Hello, {{ name }}!</h1>
  <p>This name came from the session cookie.</p>
  <p><a href="/">Back to form</a></p>
{% else %}
  <h1>No name in session.</h1>
  <p><a href="/">Go back and enter your name.</a></p>
{% endif %}
"""


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        session["name"] = request.form.get("name", "").strip()
        # Redirect to the greeting page using a hard-coded path
        return redirect("/hello")

    name = session.get("name")
    return render_template_string(INDEX_HTML, name=name)


@app.route("/hello")
def hello():
    name = session.get("name")
    return render_template_string(HELLO_HTML, name=name)


if __name__ == "__main__":
    app.run(debug=True)

