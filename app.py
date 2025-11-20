from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'presensi_secret_key_123'

# Konfigurasi MySQL
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'saputra19'
app.config['MYSQL_DB'] = 'presensi_db2'

mysql = MySQL(app)

# Routes
@app.route('/')
def home():
    if 'loggedin' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
        user = cur.fetchone()
        cur.close()
        
        if user:
            session['loggedin'] = True
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['nama'] = user[3]
            session['role'] = user[4]
            flash('Login berhasil!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Username atau password salah!', 'danger')
    
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    
    # Cek apakah sudah presensi hari ini
    cur = mysql.connection.cursor()
    today = datetime.now().strftime('%Y-%m-%d')
    
    cur.execute("""
        SELECT * FROM presensi 
        WHERE user_id = %s AND DATE(waktu) = %s 
        ORDER BY waktu DESC
    """, (session['user_id'], today))
    
    presensi_hari_ini = cur.fetchall()
    cur.close()
    
    return render_template('dashboard.html', 
                         presensi=presensi_hari_ini,
                         nama=session['nama'])

@app.route('/presensi/masuk', methods=['POST'])
def presensi_masuk():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    
    keterangan = request.form.get('keterangan', '')
    
    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO presensi (user_id, nama, jenis, keterangan) 
        VALUES (%s, %s, 'masuk', %s)
    """, (session['user_id'], session['nama'], keterangan))
    
    mysql.connection.commit()
    cur.close()
    
    flash('Presensi masuk berhasil!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/presensi/pulang', methods=['POST'])
def presensi_pulang():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    
    keterangan = request.form.get('keterangan', '')
    
    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO presensi (user_id, nama, jenis, keterangan) 
        VALUES (%s, %s, 'pulang', %s)
    """, (session['user_id'], session['nama'], keterangan))
    
    mysql.connection.commit()
    cur.close()
    
    flash('Presensi pulang berhasil!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/data-presensi')
def data_presensi():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    
    cur = mysql.connection.cursor()
    
    if session['role'] == 'admin':
        # Admin bisa lihat semua data
        cur.execute("""
            SELECT p.*, u.nama as nama_user 
            FROM presensi p 
            JOIN users u ON p.user_id = u.id 
            ORDER BY p.waktu DESC
        """)
    else:
        # User hanya lihat data sendiri
        cur.execute("""
            SELECT * FROM presensi 
            WHERE user_id = %s 
            ORDER BY waktu DESC
        """, (session['user_id'],))
    
    data_presensi = cur.fetchall()
    cur.close()
    
    return render_template('data_presensi.html', 
                         presensi=data_presensi,
                         role=session['role'])

@app.route('/logout')
def logout():
    session.clear()
    flash('Anda telah logout!', 'info')
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)