from flask import Flask, render_template, request, redirect, session, flash, url_for
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import os
from werkzeug.utils import secure_filename
import time


app = Flask(__name__)
app.secret_key = 'secret123'

# ================= DATABASE =================
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="db_penerimaan_siswa_baru_novrii"
    )
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png','jpg','jpeg','pdf'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
# ================= LOGIN =================
@app.route('/')
@app.route('/login_novri', methods=['GET', 'POST'])
def login_novri():
    if request.method == 'POST':
        db = get_db()
        cursor = db.cursor(dictionary=True)

        username = request.form['username']
        password = request.form['password']

        cursor.execute("""
            SELECT u.*, c.nama 
            FROM tbl_users_novri u
            LEFT JOIN siswa_novri c ON u.id_user = c.id_user
            WHERE u.username = %s
        """, (username,))
        
        user = cursor.fetchone()
        db.close()

        if user and check_password_hash(user['password'], password):
            session['login_novri'] = True
            session['id_user'] = user['id_user']
            session['nama'] = user.get('nama', username)
            session['role'] = user['role']

            if user['role'] == 'admin':
                return redirect(url_for('dashboard_admin'))
            else:
                return redirect(url_for('dashboard_siswa'))

        flash("Username atau Password salah", "danger")

    return render_template('login.html')


# ================= REGISTER =================
@app.route('/daftar', methods=['GET', 'POST'])
def daftar():
    if request.method == 'POST':
        db = get_db()
        cursor = db.cursor()

        username = request.form['username']
        password = generate_password_hash(request.form['password'])

        cursor.execute("""
            INSERT INTO tbl_users_novri (username, password, role)
            VALUES (%s, %s, 'calon_siswa')
        """, (username, password))

        db.commit()
        db.close()

        flash("Registrasi berhasil", "success")
        return redirect(url_for('login_novri'))

    return render_template('daftar.html')


# ================= DASHBOARD ADMIN =================
@app.route('/dashboard_admin')
def dashboard_admin():
    if 'login_novri' not in session or session['role'] != 'admin':
        return redirect(url_for('login_novri'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) as total FROM siswa_novri")
    total_calon = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) as total FROM hasil_seleksi_novri WHERE status='lulus'")
    lulus = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) as total FROM hasil_seleksi_novri WHERE status='tidak_lulus'")
    tidak_lulus = cursor.fetchone()['total']

    # Get verifikasi status counts
    cursor.execute("SELECT COUNT(*) as total FROM siswa_novri WHERE status_verifikasi='pending'")
    pending = cursor.fetchone()['total']

    cursor.execute("""
        SELECT id_siswa, nama, nisn, asal_sekolah, status_verifikasi 
        FROM siswa_novri 
        ORDER BY id_siswa DESC 
        LIMIT 10
    """)
    data_calon_siswa = cursor.fetchall()

    db.close()

    return render_template('dashboard_admin.html',
        total_calon=total_calon,
        lulus=lulus,
        tidak_lulus=tidak_lulus,
        pending=pending,
        data_calon_siswa=data_calon_siswa,
        nama=session['nama']
    )


# ================= DATA CALON SISWA =================
@app.route('/data_siswa')
def data_siswa():
    if 'login_novri' not in session or session['role'] != 'admin':
        return redirect(url_for('login_novri'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT u.username, c.*, n.rata_rata
        FROM siswa_novri c
        JOIN tbl_users_novri u ON c.id_user = u.id_user
        LEFT JOIN siswa_novri s ON c.id_siswa = s.id_siswa
        LEFT JOIN nilai_siswa_novri n ON s.id_siswa = n.id_siswa
        ORDER BY c.tanggal_daftar DESC
    """)

    data = cursor.fetchall()
    db.close()

    return render_template('admin_data_siswa_novri.html', data_siswa=data)


# ================= VERIFIKASI =================
@app.route('/admin/verifikasi')
def admin_verifikasi():
    if 'login_novri' not in session or session['role'] != 'admin':
        return redirect(url_for('login_novri'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT c.id_siswa, u.username, c.nama, c.nisn, c.asal_sekolah, c.status_verifikasi
        FROM siswa_novri c
        JOIN tbl_users_novri u ON c.id_user = u.id_user
        ORDER BY c.status_verifikasi
    """)

    data = cursor.fetchall()
    db.close()

    return render_template('admin_verifikasi_ppdb_novri.html', data=data)


@app.route('/admin/verifikasi/<int:id_siswa>/<status>')
def proses_verifikasi(id_siswa, status):
    if 'login_novri' not in session or session['role'] != 'admin':
        return redirect(url_for('login_novri'))

    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        UPDATE siswa_novri
        SET status_verifikasi = %s
        WHERE id_siswa = %s
    """, (status, id_siswa))

    db.commit()
    db.close()

    flash("Status berhasil diupdate", "success")
    return redirect(url_for('admin_verifikasi'))


# ================= NILAI =================
@app.route('/admin_nilai_siswa')
def admin_nilai_siswa():
    if 'login_novri' not in session or session['role'] != 'admin':
        return redirect(url_for('login_novri'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            u.username,
            s.nama,

            -- SEMESTER 1
            (n.pai_s1 + n.pkn_s1 + n.indo_s1 + n.mat_s1 + n.ipa_s1 + n.ips_s1 + n.inggris_s1)/7 AS smt1_avg,

            -- SEMESTER 2
            (n.pai_s2 + n.pkn_s2 + n.indo_s2 + n.mat_s2 + n.ipa_s2 + n.ips_s2 + n.inggris_s2)/7 AS smt2_avg,

            -- SEMESTER 3
            (n.pai_s3 + n.pkn_s3 + n.indo_s3 + n.mat_s3 + n.ipa_s3 + n.ips_s3 + n.inggris_s3)/7 AS smt3_avg,

            -- SEMESTER 4
            (n.pai_s4 + n.pkn_s4 + n.indo_s4 + n.mat_s4 + n.ipa_s4 + n.ips_s4 + n.inggris_s4)/7 AS smt4_avg,

            -- SEMESTER 5
            (n.pai_s5 + n.pkn_s5 + n.indo_s5 + n.mat_s5 + n.ipa_s5 + n.ips_s5 + n.inggris_s5)/7 AS smt5_avg,

            -- RATA-RATA TOTAL
            n.rata_rata

        FROM nilai_siswa_novri n
        JOIN siswa_novri s ON n.id_siswa = s.id_siswa
        JOIN tbl_users_novri u ON s.id_user = u.id_user

        ORDER BY n.rata_rata DESC
    """)

    data = cursor.fetchall()
    db.close()

    return render_template('admin_nilai_siswa_novri.html', data=data)

@app.route('/ppdb_siswa', methods=['GET', 'POST'])
def ppdb_siswa():
    if 'login_novri' not in session or session['role'] != 'calon_siswa':
        return redirect(url_for('login_novri'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    # ================= GET JURUSAN =================
    cursor.execute("SELECT * FROM jurusan_novri")
    jurusan = cursor.fetchall()

    # ================= POST =================
    if request.method == 'POST':
        try:
            cursor = db.cursor()
            cursor.execute("SELECT id_siswa FROM siswa_novri WHERE id_user=%s", (session['id_user'],))
            cek = cursor.fetchone()

            if cek:
                flash("Kamu sudah mengisi formulir!", "warning")
                return redirect(url_for('dashboard_siswa'))
            # 1. INSERT calon siswa
            cursor.execute("""
                INSERT INTO siswa_novri 
                (id_user, nisn, nama, tempat_lahir, tanggal_lahir, jenis_kelamin, alamat, asal_sekolah, no_hp, id_jurusan, status_verifikasi)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'pending')
            """, (
                session['id_user'],
                request.form['nisn'],
                request.form['nama'],
                request.form['tempat_lahir'],
                request.form['tanggal_lahir'],
                request.form['jenis_kelamin'],
                request.form['alamat'],
                request.form['asal_sekolah'],
                request.form['no_hp'],
                request.form['id_jurusan']
            ))

            id_siswa = cursor.lastrowid

            # 2. INSERT orang tua
            cursor.execute("""
                INSERT INTO orang_tua_novri
                (id_siswa, nama_ayah, nama_ibu, pekerjaan_ayah, pekerjaan_ibu, no_hp)
                VALUES (%s,%s,%s,%s,%s,%s)
            """, (
                id_siswa,
                request.form['nama_ayah'],
                request.form['nama_ibu'],
                request.form['pekerjaan_ayah'],
                request.form['pekerjaan_ibu'],
                request.form['no_hp_ortu']
            ))

            db.commit()
            flash('Formulir berhasil disimpan!', 'success')

            return redirect(url_for('dashboard_siswa'))

        except Exception as e:
            db.rollback()
            flash(f'Error: {str(e)}', 'danger')

    db.close()
    return render_template('ppdb_siswa.html',
        nama=session['nama'],
        jurusan=jurusan
    )
# ================= PROSES KELULUSAN =================
@app.route('/proses_kelulusan', methods=['POST'])
def proses_kelulusan():
    if 'login_novri' not in session or session['role'] != 'admin':
        return redirect(url_for('login_novri'))

    db = get_db()
    cursor = db.cursor()

    try:
        # 1. INSERT / UPDATE hasil seleksi
        cursor.execute("""
            INSERT INTO hasil_seleksi_novri (id_siswa, nilai_akhir, status)
            SELECT 
                s.id_siswa,
                n.rata_rata,
                CASE 
                    WHEN n.rata_rata >= 80 THEN 'lulus'
                    ELSE 'tidak_lulus'
                END
            FROM siswa_novri s
            JOIN nilai_siswa_novri n ON s.id_siswa = n.id_siswa
            WHERE s.status_verifikasi='diterima'
            ON DUPLICATE KEY UPDATE
                nilai_akhir=VALUES(nilai_akhir),
                status=VALUES(status)
        """)

        # 2. UPDATE status di tabel siswa
        cursor.execute("""
            UPDATE siswa_novri s
            JOIN nilai_siswa_novri n ON s.id_siswa = n.id_siswa
            SET s.status_seleksi = 
                CASE 
                    WHEN n.rata_rata >= 80 THEN 'lulus'
                    ELSE 'tidak_lulus'
                END
            WHERE s.status_verifikasi='diterima'
        """)

        db.commit()
        flash("Kelulusan berhasil diproses!", "success")

    except Exception as e:
        db.rollback()
        flash(f"Error: {str(e)}", "danger")

    db.close()
    return redirect(url_for('admin_data_kelulusan'))
# ================= DATA KELULUSAN =================
@app.route('/admin_data_kelulusan')
def admin_data_kelulusan():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT s.nama, n.rata_rata
        FROM siswa_novri s
        LEFT JOIN nilai_siswa_novri n ON s.id_siswa = n.id_siswa
        WHERE s.status_verifikasi='diterima'
    """)
    calon_lulus = cursor.fetchall()

    cursor.execute("""
        SELECT c.nama, h.nilai_akhir, h.status
        FROM hasil_seleksi_novri h
        JOIN siswa_novri c ON h.id_siswa = c.id_siswa
    """)
    data = cursor.fetchall()

    db.close()

    return render_template('admin_kelulusan_novri.html',
        calon_lulus=calon_lulus,
        data=data,
        nama=session['nama']
    )
@app.route('/dashboard_siswa')
def dashboard_siswa():
    if 'login_novri' not in session:
        return redirect(url_for('login_novri'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT id_siswa, status_verifikasi 
        FROM siswa_novri 
        WHERE id_user=%s
    """, (session['id_user'],))
    
    calon = cursor.fetchone()

    status = "Belum isi data" if not calon else "Sudah isi data"

    dokumen = 0
    status_kelulusan = None
    status_verifikasi = None

    if calon:
        id_siswa = calon['id_siswa']

        # ================= DOKUMEN =================
        cursor.execute("""
        SELECT 
        (CASE WHEN kk IS NOT NULL THEN 1 ELSE 0 END +
        CASE WHEN akta IS NOT NULL THEN 1 ELSE 0 END +
        CASE WHEN ktp_ortu IS NOT NULL THEN 1 ELSE 0 END) as total
        FROM dokumen_novri
        WHERE id_siswa=%s
        """, (id_siswa,))
        row = cursor.fetchone()
        dokumen = row['total'] if row else 0

        # ================= STATUS VERIFIKASI =================
        cursor.execute("""
            SELECT status_verifikasi 
            FROM siswa_novri
            WHERE id_siswa=%s
        """, (id_siswa,))
        
        verif = cursor.fetchone()
        if verif:
            status_verifikasi = verif['status_verifikasi']

        # ================= STATUS KELULUSAN =================
        cursor.execute("""
            SELECT status 
            FROM hasil_seleksi_novri
            WHERE id_siswa=%s
        """, (id_siswa,))
        hasil = cursor.fetchone()
        if hasil:
            status_kelulusan = hasil['status']
    db.close()

    return render_template('dashboard_siswa.html',
        nama=session['nama'],
        status=status,
        dokumen=dokumen,
        status_kelulusan=status_kelulusan,
        status_verifikasi=status_verifikasi   # ✅ kirim ke HTML
    )
# ================= FILE VALIDATION =================
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
@app.route('/upload_dokumen', methods=['POST'])
def upload_dokumen():
    if 'login_novri' not in session:
        return redirect(url_for('login_novri'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT id_siswa FROM siswa_novri WHERE id_user=%s", (session['id_user'],))
    calon = cursor.fetchone()

    if not calon:
        flash("Isi formulir dulu!", "warning")
        return redirect(url_for('dashboard_siswa'))

    id_siswa = calon['id_siswa']

    files = {}

    for field in ['kk', 'akta', 'ktp_ortu']:
        file = request.files.get(field)

        if file and allowed_file(file.filename):
            filename = str(int(time.time())) + "_" + secure_filename(file.filename)
            path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(path)
            files[field] = filename
        else:
            files[field] = None

    cursor.execute("SELECT id_dokumen FROM dokumen_novri WHERE id_siswa=%s", (id_siswa,))
    exist = cursor.fetchone()

    if exist:
        cursor.execute("""
            UPDATE dokumen_novri
            SET kk=%s, akta=%s, ktp_ortu=%s
            WHERE id_siswa=%s
        """, (files['kk'], files['akta'], files['ktp_ortu'], id_siswa))
    else:
        cursor.execute("""
            INSERT INTO dokumen_novri (id_siswa, kk, akta, ktp_ortu)
            VALUES (%s,%s,%s,%s)
        """, (id_siswa, files['kk'], files['akta'], files['ktp_ortu']))

    db.commit()
    db.close()

    flash("Upload berhasil!", "success")
    return redirect(url_for('dashboard_siswa'))

@app.route('/nilai_siswa', methods=['GET', 'POST'])
def nilai_siswa():
    if 'login_novri' not in session or session['role'] != 'calon_siswa':
        return redirect(url_for('login_novri'))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    # ambil siswa dari user login
    cursor.execute("""
        SELECT id_siswa, nama
        FROM siswa_novri
        WHERE id_user = %s
    """, (session['id_user'],))

    siswa = cursor.fetchone()

    if not siswa:
        flash("Data siswa belum ditemukan!", "warning")
        return redirect(url_for('dashboard_siswa'))

    if request.method == 'POST':

        def val(n):
            return float(request.form.get(n) or 0)

        data = (
            siswa['id_siswa'],

            val('pai_s1'), val('pkn_s1'), val('indo_s1'), val('mat_s1'), val('ipa_s1'), val('ips_s1'), val('inggris_s1'),
            val('pai_s2'), val('pkn_s2'), val('indo_s2'), val('mat_s2'), val('ipa_s2'), val('ips_s2'), val('inggris_s2'),
            val('pai_s3'), val('pkn_s3'), val('indo_s3'), val('mat_s3'), val('ipa_s3'), val('ips_s3'), val('inggris_s3'),
            val('pai_s4'), val('pkn_s4'), val('indo_s4'), val('mat_s4'), val('ipa_s4'), val('ips_s4'), val('inggris_s4'),
            val('pai_s5'), val('pkn_s5'), val('indo_s5'), val('mat_s5'), val('ipa_s5'), val('ips_s5'), val('inggris_s5'),
        )

        rata = sum(data[1:]) / (len(data) - 1)

        cursor.execute("""
            SELECT id_nilai FROM nilai_siswa_novri WHERE id_siswa=%s
        """, (siswa['id_siswa'],))

        exist = cursor.fetchone()

        if exist:
            cursor.execute("""
                UPDATE nilai_siswa_novri SET
                pai_s1=%s,pkn_s1=%s,indo_s1=%s,mat_s1=%s,ipa_s1=%s,ips_s1=%s,inggris_s1=%s,
                pai_s2=%s,pkn_s2=%s,indo_s2=%s,mat_s2=%s,ipa_s2=%s,ips_s2=%s,inggris_s2=%s,
                pai_s3=%s,pkn_s3=%s,indo_s3=%s,mat_s3=%s,ipa_s3=%s,ips_s3=%s,inggris_s3=%s,
                pai_s4=%s,pkn_s4=%s,indo_s4=%s,mat_s4=%s,ipa_s4=%s,ips_s4=%s,inggris_s4=%s,
                pai_s5=%s,pkn_s5=%s,indo_s5=%s,mat_s5=%s,ipa_s5=%s,ips_s5=%s,inggris_s5=%s,
                rata_rata=%s
                WHERE id_siswa=%s
            """, data[1:] + (rata, siswa['id_siswa']))
        else:
            cursor.execute("""
                INSERT INTO nilai_siswa_novri (
                id_siswa,
                pai_s1,pkn_s1,indo_s1,mat_s1,ipa_s1,ips_s1,inggris_s1,
                pai_s2,pkn_s2,indo_s2,mat_s2,ipa_s2,ips_s2,inggris_s2,
                pai_s3,pkn_s3,indo_s3,mat_s3,ipa_s3,ips_s3,inggris_s3,
                pai_s4,pkn_s4,indo_s4,mat_s4,ipa_s4,ips_s4,inggris_s4,
                pai_s5,pkn_s5,indo_s5,mat_s5,ipa_s5,ips_s5,inggris_s5,
                rata_rata
                ) VALUES (%s,
                %s,%s,%s,%s,%s,%s,%s,
                %s,%s,%s,%s,%s,%s,%s,
                %s,%s,%s,%s,%s,%s,%s,
                %s,%s,%s,%s,%s,%s,%s,
                %s,%s,%s,%s,%s,%s,%s,
                %s)
            """, data + (rata,))

        db.commit()
        db.close()

        flash("Nilai berhasil disimpan!", "success")
        return redirect(url_for('dashboard_siswa'))

    db.close()
    return render_template('nilai_siswa.html', siswa=siswa)

# ================= LOGOUT =================
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_novri'))


# ================= RUN =================
if __name__ == '__main__':
    app.run(debug=True)
