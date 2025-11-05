from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd
import os
import matplotlib.pyplot as plt
from io import BytesIO
import base64

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

LOG_FILE = "streetlight_logs.csv"
ERROR_LOG_FILE = "error_logs.csv"

AUTHORIZED_USERS = {
    "admin": "password123",
    "user1": "pass1",
    "user2": "pass2"
}

def load_csv(filename):
    if os.path.exists(filename):
        return pd.read_csv(filename)
    else:
        return pd.DataFrame()

def generate_graph(df):
    if df.empty:
        return None
    plt.figure(figsize=(10, 4))
    plt.plot(df['Timestamp'], df['Actual_Brightness'], label='Brightness (%)', color='orange')
    plt.plot(df['Timestamp'], df['Energy_Consumption'], label='Energy (W)', color='green')
    plt.xticks(rotation=45)
    plt.xlabel("Timestamp")
    plt.ylabel("Values")
    plt.title("Brightness and Power Consumption Over Time")
    plt.legend()
    plt.tight_layout()
    img = BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    graph_url = base64.b64encode(img.getvalue()).decode()
    plt.close()
    return graph_url

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        userid = request.form.get('userid')
        password = request.form.get('password')
        if userid in AUTHORIZED_USERS and AUTHORIZED_USERS[userid] == password:
            session['user'] = userid
            return redirect(url_for('dashboard'))
        else:
            return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))

    streetlight_logs = load_csv(LOG_FILE)
    error_logs = load_csv(ERROR_LOG_FILE)

    recent_logs = streetlight_logs.tail(10) if not streetlight_logs.empty else pd.DataFrame()
    graph_url = generate_graph(recent_logs) if not recent_logs.empty else None

    return render_template("dashboard.html",
                           streetlight_logs=recent_logs.to_dict(orient='records'),
                           error_logs=error_logs.to_dict(orient='records'),
                           graph_url=graph_url,
                           user=session['user'])

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
