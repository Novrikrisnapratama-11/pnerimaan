import mysql.connector
from werkzeug.security import generate_password_hash

# =========================
# 🔥 KONEKSI DATABASE
# =========================
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="db_penerimaan_siswa_baru_novrii"
    )

# =========================
# 🔥 INPUT USER
# =========================
nama = input("Masukkan nama: ")
username = input("Masukkan Username: ")
password = input("Masukkan Password: ")
role = input("Masukkan Role (admin / calon_siswa): ")

# Validasi role
if role not in ['admin', 'calon_siswa']:
    print("❌ Role harus 'admin' atau 'calon_siswa'")
    exit()

# Hash password
password_hash = generate_password_hash(password)

# =========================
# 🔥 INSERT KE DATABASE
# =========================
try:
    db = get_db()
    cursor = db.cursor()

    # Cek username sudah ada atau belum
    cursor.execute(
        "SELECT * FROM tbl_users_novri WHERE username=%s",
        (username,)
    )
    if cursor.fetchone():
        print("❌ Username sudah digunakan")
        db.close()
        exit()

    # Insert user
    cursor.execute("""
        INSERT INTO tbl_users_novri (nama,username, password, role)
        VALUES (%s, %s, %s,%s)
    """, (nama,username, password_hash, role))

    db.commit()
    db.close()

    print("✅ User berhasil ditambahkan!")

except Exception as e:
    print("❌ Error:", e)