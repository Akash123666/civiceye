from flask import Flask, render_template, request, jsonify, redirect
import os, sqlite3
from datetime import datetime

app = Flask(__name__)
# Dhyan rahe folder ka naam 'uploads' hi ho static ke andar
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Database set-up
def init_db():
    conn = sqlite3.connect('database.db')
    conn.execute('''CREATE TABLE IF NOT EXISTS reports 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  category TEXT, 
                  lat REAL, 
                  lon REAL, 
                  img TEXT, 
                  time TEXT)''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/submit', methods=['POST'])
def submit():
    cat = request.form.get('category')
    lat = request.form.get('lat')
    lon = request.form.get('lon')
    file = request.files['image']
    
    if file:
        # Unique filename banana taaki purani photos overwrite na ho
        filename = datetime.now().strftime("%Y%m%d%H%M%S") + "_" + file.filename
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        # Database mein save karna
        conn = sqlite3.connect('database.db')
        conn.execute("INSERT INTO reports (category, lat, lon, img, time) VALUES (?, ?, ?, ?, ?)", 
                     (cat, lat, lon, filename, datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit()
        conn.close()
    return redirect('/')

@app.route('/get_reports')
def get_reports():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT category, lat, lon, img FROM reports")
    data = [{"cat": r[0], "lat": r[1], "lon": r[2], "img": r[3]} for r in cursor.fetchall()]
    conn.close()
    return jsonify(data)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)