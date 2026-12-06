import os
from flask import Flask

app = Flask(__name__)

@app.route("/")
def index():
    secret = os.environ.get("TEST_SECRET", "brak zmiennej")
    return f"<h1>Czatbot Merit</h1><p>Aplikacja działa na Azure App Service.</p><p>TEST_SECRET: {secret}</p>"

if __name__ == "__main__":
    app.run(debug=True)