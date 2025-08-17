import threading
import requests
import streamlit as st
from flask import Flask, jsonify, request
import json

# -------------------------
# 1️⃣ Flask Backend
# -------------------------
flask_app = Flask(__name__)
DATA = []

@flask_app.route("/add", methods=["POST"])
def add_data():
    data = request.json
    DATA.append(data.get("value", 0))
    return jsonify({"status": "success", "total_entries": len(DATA)})

@flask_app.route("/stats")
def get_stats():
    if DATA:
        return jsonify({
            "max": max(DATA),
            "min": min(DATA),
            "average": sum(DATA)/len(DATA),
            "values": DATA
        })
    return jsonify({"max": 0, "min": 0, "average": 0, "values": []})

def run_flask():
    flask_app.run(host="127.0.0.1", port=5000, debug=False)

threading.Thread(target=run_flask, daemon=True).start()

# -------------------------
# 2️⃣ Streamlit Hosts Custom Dashboard
# -------------------------
st.set_page_config(page_title="Custom HTML Dashboard", layout="wide")

# Fetch data from Flask
try:
    stats = requests.get("http://127.0.0.1:5000/stats").json()
except:
    stats = {"max": 0, "min": 0, "average": 0, "values": []}

# HTML + CSS + JS dashboard
dashboard_html = f"""
<!DOCTYPE html>
<html>
<head>
<style>
body {{
    font-family: Arial, sans-serif;
    margin: 0; padding: 0; background: #f0f2f6;
}}
.header {{
    background-color: #6b46c1;
    color: white;
    padding: 20px;
    text-align: center;
}}
.container {{
    display: flex;
    justify-content: space-around;
    margin: 20px;
}}
.card {{
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    text-align: center;
    width: 200px;
}}
.chart {{
    width: 90%;
    height: 300px;
    margin: auto;
}}
input[type="number"] {{
    padding: 8px;
    width: 80%;
    border-radius: 6px;
    border: 1px solid #ccc;
    margin-bottom: 10px;
}}
button {{
    padding: 8px 15px;
    border: none;
    background: orange;
    color: white;
    border-radius: 6px;
    cursor: pointer;
}}
button:hover {{ background-color: #553c9a; }}
</style>
</head>
<body>
<div class="header">
    <h1>Custom Dashboard</h1>
</div>

<div class="container">
    <div class="card">
        <h3>Max</h3>
        <p>{stats["max"]}</p>
    </div>
    <div class="card">
        <h3>Min</h3>
        <p>{stats["min"]}</p>
    </div>
    <div class="card">
        <h3>Average</h3>
        <p>{round(stats["average"],2)}</p>
    </div>
</div>

<div class="container">
    <div class="card">
        <h3>Add New Value</h3>
        <input type="number" id="valueInput" placeholder="Enter number"/>
        <button onclick="submitValue()">Submit</button>
        <p id="status"></p>
    </div>
</div>

<div class="chart">
    <canvas id="lineChart"></canvas>
</div>

<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<script>
// Draw chart
const ctx = document.getElementById('lineChart').getContext('2d');
const data = {json.dumps(stats["values"])};
const chart = new Chart(ctx, {{
    type: 'line',
    data: {{
        labels: data.map((_, i) => i+1),
        datasets: [{{
            label: 'Values',
            data: data,
            borderColor: '#6b46c1',
            backgroundColor: 'rgba(107,70,193,0.2)',
            tension: 0.3
        }}]
    }},
    options: {{
        responsive: true,
        plugins: {{ legend: {{ display: true }} }},
        scales: {{
            y: {{ beginAtZero: true }}
        }}
    }}
}});

// Submit new value
function submitValue() {{
    const val = document.getElementById('valueInput').value;
    fetch('http://127.0.0.1:5000/add', {{
        method: 'POST',
        headers: {{'Content-Type': 'application/json'}},
        body: JSON.stringify({{value: Number(val)}})
    }}).then(res => res.json()).then(data => {{
        document.getElementById('status').innerText = 'Submitted! Total entries: ' + data.total_entries;
        location.reload(); // reload to update chart and stats
    }})
}}
</script>

</body>
</html>
"""

st.components.v1.html(dashboard_html, height=700)
