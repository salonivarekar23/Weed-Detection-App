from dotenv import load_dotenv
load_dotenv()
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename
import os
from weed_detection_pgm import run_detection

app = Flask(__name__)

# Load sensitive settings from environment variables
app.secret_key = os.environ.get('FLASK_SECRET_KEY')

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY environment variable is not set")

# Configure folders
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs('uploads', exist_ok=True)
os.makedirs('static/results', exist_ok=True)

# Login credentials from environment variables
USERNAME = os.environ.get('APP_USERNAME')
PASSWORD = os.environ.get('APP_PASSWORD')

if not USERNAME or not PASSWORD:
    raise RuntimeError("APP_USERNAME and APP_PASSWORD must be set")

# ------------------ ROUTES ------------------ #

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == USERNAME and password == PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error="Invalid credentials")

    return render_template('login.html')


@app.route('/home', methods=['GET', 'POST'])
def index():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    result_img = None

    if request.method == 'POST':
        file = request.files['image']

        if file and file.filename:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            result_img = run_detection(filepath)

    return render_template('index.html', result_img=result_img)


@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))


# -------------------------------------------- #

if __name__ == '__main__':
    app.run(debug=False)
