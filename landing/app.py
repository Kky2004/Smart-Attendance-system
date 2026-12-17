import os

from flask import Flask, render_template

app = Flask(__name__)

# Address of the deployed Streamlit app. Set SNAPCLASS_APP_URL when you deploy;
# the default is a placeholder on a reserved domain that goes nowhere.
APP_URL = os.environ.get("SNAPCLASS_APP_URL", "https://snapclass.example")


@app.route('/')
def home():
    return render_template('index.html', app_url=APP_URL)


if __name__ == '__main__':
    app.run(debug=True, port=5002)
