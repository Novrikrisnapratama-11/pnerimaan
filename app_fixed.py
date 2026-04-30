from flask import Flask, render_template, request, redirect, session, flash, url_for
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'novri12'

# ---------------- KONEKSI DATABASE ----------------
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="db_penerimaan_siswa_baru_novrii"
    )

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ---------------- LOGIN ----------------
@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT u.*, c.nama FROM tbl_users_novri u LEFT JOIN calon_siswa_novri c ON u.id_user = c.id_user WHERE u.username=%s",
            (username,)
        )
        user = cursor.fetchone()
        db.close()

        if user and check_password_hash(user['password'], password):
            session['login'] = True
            session['id_user'] = user['id_user']
            session['nama'] = user.get('nama', username)
            session['role'] = user['role']

            if user['role'] == 'admin':
                return redirect(url_for('dashboard_admin'))
            else:
                return redirect(url_for('dashboard_siswa'))

        flash("Username atau Password salah", "danger")

    return render_template('login.html')

@app.route('/daftar', methods=['GET', 'POST'])
def daftar():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        password_hash = generate_password_hash(password)

        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM tbl_users_novri WHERE username=%s",
            (username,)
        )
        if cursor.fetchone():
            flash("Username sudah digunakan", "danger")
            db.close()
            return redirect(url_for('daftar'))

        cursor.execute(
            """
            INSERT INTO tbl_users_novri
            (username, password, role)
            VALUES (%s, %s, %s)
            """,
            (username, password_hash, 'calon_siswa')
        )

        db.commit()
        db.close()
        flash("Registrasi berhasil, silakan login", "success")
        return redirect(url_for('login'))

    return render_template('daftar.html')

@app.route('/dashboard_siswa')
def dashboard_siswa():
    if 'login' not in session or session['role'] != 'calon_siswa':
        return redirect(url_for('login'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Ambil data calon_siswa
    cursor.execute("""
        SELECT status_verifikasi
        FROM calon_siswa_novri
        WHERE id_user = %s
    """, (session['id_user'],))

    calon = cursor.fetchone()

    # Tentukan status
    if not calon:
        status_cal = "Belum Mengisi Data Calon Siswa"
    elif calon['status_verifikasi'] == 'pending':
        status_cal = "Menunggu Verifikasi"
    elif calon['status_verifikasi'] == 'diterima':
        status_cal = "Diterima"
    else:
        status_cal = "Ditolak"

    # Hitung dokumen
    cursor.execute("""
        SELECT COUNT(*) AS total_dokumen
        FROM dokumen_novri
        WHERE id_calon = (SELECT id_calon FROM calon_siswa_novri WHERE id_user = %s)
    """, (session['id_user'],))

    dokumen = cursor.fetchone()

    total_dokumen = dokumen['total_dokumen'] if dokumen else 0
    total_wajib = 3

    cursor.close()
    db.close()

    return render_template(
        'dashboard_siswa.html',
        nama=session['nama'],
        status_cal=status_cal,
        total_dokumen=total_dokumen,
        total_wajib=total_wajib
    )

@app.route('/status_cal')
def status_cal():
    if 'login' not in session or session['role'] != 'calon_siswa':
        return redirect(url_for('login'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM calon_siswa_novri
        WHERE id_user = %s
    """, (session['id_user'],))

    data = cursor.fetchone()
    db.close()

    return render_template(
        'status_ppdb_novri.html',
        data=data
    )

@app.route('/data_siswa')
def data_siswa():
    if 'login' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
       SELECT 
            u.username,
            c.nisn,
            c.nama,
            c.tempat_lahir,
            c.jenis_kelamin,
            c.alamat,
            c.asal_sekolah,
            c.no_hp,
            c.status_seleksi,
            c.status_verifikasi
        FROM calon_siswa_novri c
        INNER JOIN tbl_users_novri u 
            ON c.id_user = u.id_user;
        
    """)
    data_siswa = cursor.fetchall()

    db.close()

    return render_template(
        "admin_data_siswa_novri.html",
        data_siswa=data_siswa
    )


@app.route('/calon_siswa', methods=['GET', 'POST'])
def calon_siswa():
    if 'login' not in session or session['role'] != 'calon_siswa':
        return redirect(url_for('login'))

    if request.method == 'POST':
        nisn = request.form['nisn']
        nama = request.form['nama']
        tempat_lahir = request.form['tempat_lahir']
        tanggal_lahir = request.form['tanggal_lahir']
        jenis_kelamin = request.form['jenis_kelamin']
        alamat = request.form['alamat']
        asal_sekolah = request.form['asal_sekolah']
        no_hp = request.form['no_hp']

        db = get_db()
        cursor = db.cursor()

        cursor.execute("""
            INSERT INTO calon_siswa_novri
            (id_user, nisn, nama, tempat_lahir,
            tanggal_lahir, jenis_kelamin,
            alamat, asal_sekolah, no_hp)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            session['id_user'],
            nisn,
            nama,
            tempat_lahir,
            tanggal_lahir,
            jenis_kelamin,
            alamat,
            asal_sekolah,
            no_hp
        ))

        db.commit()
        db.close()
        flash("Data Calon Siswa berhasil disimpan", "success")
        return redirect(url_for('dashboard_siswa'))

    return render_template('ppdb_siswa.html')

# ---------------- DASHBOARD ADMIN ----------------
@app.route('/dashboard_admin')\ndef dashboard_admin():\n    if 'login' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total_user FROM tbl_users_novri")
    total_user = cursor.fetchone()

    cursor.execute("SELECT COUNT(*) AS total_calon FROM tbl_users_novri WHERE role='calon_siswa'")
    total_calon = cursor.fetchone()

    cursor.execute("""
        SELECT COUNT(*) AS total_pending
        FROM calon_siswa_novri
        WHERE status_verifikasi = 'pending'
    """)
    pending = cursor.fetchone()


    return render_template(
        'dashboard_admin.html',
        nama=session['nama'],
        total_user=total_user['total_user'],
        total_calon=total_calon['total_calon'],
        pending=pending)
@app.route('/admin_kelulusan')
def admin_kelulusan():
    if 'login' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))

    PASSING_GRADE = 75

    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Ambil calon yang DITERIMA & PUNYA NILAI
    cursor.execute("""
        SELECT 
            c.id_user,
            AVG(n.rata_rata) AS nilai_akhir
        FROM calon_siswa_novri c
        JOIN hasil_seleksi_novri h ON c.id_calon = h.id_calon
        JOIN nilai_siswa_novri n ON c.id_calon = n.id_siswa
        WHERE c.status_verifikasi = 'diterima'
        GROUP BY c.id_user
    """)

    hasil = cursor.fetchall()

    for h in hasil:
        status = 'lulus' if h['nilai_akhir'] >= PASSING_GRADE else 'tidak_lulus'

        cursor.execute("""
            UPDATE hasil_seleksi_novri
            SET status = %s
            WHERE id_calon = (SELECT id_calon FROM calon_siswa_novri WHERE id_user = %s)
        """, (status, h['id_user']))

    db.commit()
    db.close()

    flash("Kelulusan berhasil diproses berdasarkan nilai", "success")
    return redirect(url_for('admin_data_kelulusan'))

@app.route('/admin_data_kelulusan')
def admin_data_kelulusan():
    if 'login' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            c.nama,
            ROUND(AVG(n.rata_rata),2) AS nilai_akhir,
            h.status
        FROM calon_siswa_novri c
        JOIN hasil_seleksi_novri h ON c.id_calon = h.id_calon
        JOIN nilai_siswa_novri n ON c.id_calon = n.id_siswa
        WHERE c.status_verifikasi = 'diterima'
        GROUP BY c.id_calon
        ORDER BY nilai_akhir DESC
    """)

    data = cursor.fetchall()
    db.close()

    return render_template(
        'admin_kelulusan_novri.html',
        data=data
    )


@app.route('/upload_dokumen', methods=['GET', 'POST'])
def upload_dokumen():
    if 'login' not in session or session['role'] != 'calon_siswa':
        return redirect(url_for('login'))

    if request.method == 'POST':
        # Find id_calon
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT id_calon FROM calon_siswa_novri WHERE id_user = %s", (session['id_user'],))
        calon = cursor.fetchone()
        db.close()

        if not calon:
            flash("Lengkapi data calon siswa dulu", "danger")
            return redirect(url_for('calon_siswa'))

        id_calon = calon['id_calon']

        # Upload files
        kk = request.files['kk']
        akta = request.files['akta']
        ktp_ortu = request.files['ktp_ortu']

        db = get_db()
        cursor = db.cursor()

        if kk and allowed_file(kk.filename):
            filename = secure_filename(kk.filename)
            filename = f"{id_calon}_kk_{filename}"
            kk.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        if akta and allowed_file(akta.filename):
            filename = secure_filename(akta.filename)
            filename = f"{id_calon}_akta_{filename}"
            akta.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        if ktp_ortu and allowed_file(ktp_ortu.filename):
            filename = secure_filename(ktp_ortu.filename)
            filename = f"{id_calon}_ktp_ortu_{filename}"
            ktp_ortu.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        # Update dokumen table
        cursor.execute("""
            INSERT INTO dokumen_novri (id_calon, kk, akta, ktp_ortu)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            kk = VALUES(kk), akta = VALUES(akta), ktp_ortu = VALUES(ktp_ortu)
        """, (id_calon, kk.filename if 'kk' in locals() else None, akta.filename if 'akta' in locals() else None, ktp_ortu.filename if 'ktp_ortu' in locals() else None))

        db.commit()
        db.close()
        flash("Dokumen berhasil diupload", "success")
        return redirect(url_for('dashboard_siswa'))

    return render_template('upload_berkas.html')

@app.route('/admin/berkas_siswa/<int:id_calon>')
def berkas_siswa_admin(id_calon):
    if 'login' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT kk, akta, ktp_ortu, uploaded_at
        FROM dokumen_novri
        WHERE id_calon=%s
    """, (id_calon,))

    dokumen = cursor.fetchall()
    db.close()

    return render_template(
        'admin_berkas_siswa.html',
        dokumen=dokumen
    )

@app.route('/nilai', methods=['GET', 'POST'])
def nilai():
    if 'login' not in session or session['role'] != 'calon_siswa':
        return redirect(url_for('login'))

    # Check if calon_siswa exists
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id_calon FROM calon_siswa_novri WHERE id_user = %s", (session['id_user'],))
    calon = cursor.fetchone()
    if not calon:
        db.close()
        flash("Lengkapi data calon siswa dulu", "danger")
        return redirect(url_for('calon_siswa'))

    id_calon = calon['id_calon']

    edit_mode = request.args.get('edit') == '1'

    cursor.execute("""
        SELECT *
        FROM nilai_siswa_novri
        WHERE id_siswa = %s
    """, (id_calon,))

    nilai = cursor.fetchone()
    sudah_isi = True if nilai else False

    if request.method == 'POST' and sudah_isi and not edit_mode:
        flash("Nilai sudah diisi dan tidak bisa diinput ulang", "danger")
        db.close()
        return redirect(url_for('nilai'))

    if request.method == 'POST':
        # Extract all semester values
        subjects = ['pai', 'pkn', 'indo', 'mat', 'ipa', 'ips', 'inggris']
        all_values = []
        total = 0
        count = 0

        for subject in subjects:
            for semester in range(1, 6):
                value = float(request.form[f'{subject}_s{semester}'])
                all_values.append(value)
                total += value
                count += 1

        rata_rata = round(total / count, 2)

        cursor.execute("""
            INSERT INTO nilai_siswa_novri (id_siswa, rata_rata)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE rata_rata = %s
        """, (id_calon, rata_rata, rata_rata))

        db.commit()
        flash("Nilai berhasil disimpan", "success")
        db.close()
        return redirect(url_for('nilai'))

    db.close()

    return render_template(
        'nilai_novri.html',
        edit_mode=edit_mode
    )

@app.route('/admin_nilai_siswa')
def admin_nilai_siswa():
    if 'login' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))

    keyword = request.args.get('q', '')

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            u.id_user,
            c.nama,
            ROUND(AVG(n.rata_rata), 2) AS nilai_akhir
        FROM nilai_siswa_novri n
        JOIN calon_siswa_novri c ON n.id_siswa = c.id_calon
        JOIN tbl_users_novri u ON c.id_user = u.id_user
        WHERE c.nama LIKE %s
        GROUP BY u.id_user
        ORDER BY nilai_akhir DESC
    """, (f"%{keyword}%",))

    data = cursor.fetchall()
    db.close()

    return render_template(
        'admin_nilai_siswa_novri.html',
        data=data,
        keyword=keyword
    )


@app.route('/admin/verifikasi')
def verifikasi():
    if 'login' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            c.id_calon,
            u.username,
            c.nisn,
            c.asal_sekolah,
            c.status_verifikasi
        FROM calon_siswa_novri c
        JOIN tbl_users_novri u 
            ON c.id_user = u.id_user
        ORDER BY c.status_verifikasi ASC
    """)

    data = cursor.fetchall()
    db.close()

    return render_template(
        'admin_verifikasi_ppdb_novri.html',
        data=data
    )

@app.route('/admin/verifikasi/<int:id_calon>/<status>')
def proses_verifikasi(id_calon, status):
    if 'login' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))

    if status not in ['diterima', 'ditolak']:
        return redirect(url_for('verifikasi'))

    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        UPDATE calon_siswa_novri
        SET status_verifikasi = %s
        WHERE id_calon = %s
    """, (status, id_calon))

    if status == 'diterima':
        # Insert into hasil_seleksi
        cursor.execute("""
            INSERT INTO hasil_seleksi_novri (id_calon)
            VALUES (%s)
        """, (id_calon,))

    db.commit()
    db.close()
    flash("Status verifikasi berhasil diperbarui", "success")

    return redirect(url_for('verifikasi'))


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=True)

