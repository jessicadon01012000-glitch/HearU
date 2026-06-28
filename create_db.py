import sqlite3

conn = sqlite3.connect("hearu.db")

cursor = conn.cursor()

# Xóa bảng cũ (nếu có)
cursor.execute("DROP TABLE IF EXISTS users")

# Tạo bảng mới
cursor.execute("""
CREATE TABLE users(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    email TEXT UNIQUE NOT NULL,

    password TEXT NOT NULL,

    nickname TEXT NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")

conn.commit()

conn.close()

print("Database đã được tạo thành công!")