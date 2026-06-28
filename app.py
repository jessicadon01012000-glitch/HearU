from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
import re

from werkzeug.security import generate_password_hash, check_password_hash
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer

app = Flask(__name__)
app.secret_key = "HearU_Secret_Key_2026"

# ==========================
# Gmail Configuration
# ==========================


app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = "hearuofficialmail@gmail.com"
app.config["MAIL_PASSWORD"] = "xdsp jzji wuic khke"
app.config["MAIL_DEFAULT_SENDER"] = "hearuofficialmail@gmail.com"

mail = Mail(app)

serializer = URLSafeTimedSerializer(app.secret_key)


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        nickname = request.form["nickname"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        agree = request.form.get("agree")

        if not agree:
            return "Bạn phải đồng ý Điều khoản sử dụng."

        if password != confirm_password:
            return "Hai mật khẩu không khớp."

        if len(password) < 8:
            return "Mật khẩu phải có ít nhất 8 ký tự."

        if not re.search(r"[A-Z]", password):
            return "Mật khẩu phải có ít nhất 1 chữ hoa."

        if not re.search(r"[a-z]", password):
            return "Mật khẩu phải có ít nhất 1 chữ thường."

        if not re.search(r"[0-9]", password):
            return "Mật khẩu phải có ít nhất 1 số."

        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            return "Mật khẩu phải có ít nhất 1 ký tự đặc biệt."

        conn = sqlite3.connect("hearu.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM users WHERE email=?",
            (email,)
        )

        user = cursor.fetchone()

        if user:
            conn.close()
            return "Email này đã được đăng ký."

        hashed_password = generate_password_hash(password)

        cursor.execute("""
            INSERT INTO users(email,password,nickname)
            VALUES(?,?,?)
        """,
        (
            email,
            hashed_password,
            nickname
        ))

        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("hearu.db")
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM users
            WHERE email=?
            """,
            (email,)
        )

        user = cursor.fetchone()

        conn.close()

        if user:

            hashed_password = user[2]

            if check_password_hash(hashed_password, password):
                session["user_id"] = user[0]
                session["nickname"] = user[3]
                session["email"] = user[1]

                return redirect("/dashboard")

        return "Sai email hoặc mật khẩu."

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:

        return redirect("/login")

    return render_template(
        "dashboard.html",
        nickname=session["nickname"]
    )


@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():

    if request.method == "POST":

        email = request.form["email"]

        conn = sqlite3.connect("hearu.db")
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM users
            WHERE email=?
            """,
            (email,)
        )

        user = cursor.fetchone()

        conn.close()

        if not user:

            return "Email không tồn tại."

        # Tạo mã reset

        token = serializer.dumps(email, salt="reset-password")

        reset_link = request.host_url + "reset-password/" + token

        msg = Message(

            subject="Đặt lại mật khẩu HearU",

            sender=app.config["MAIL_USERNAME"],

            recipients=[email]

        )

        msg.body = f"""
Xin chào!

Bạn đã yêu cầu đặt lại mật khẩu cho tài khoản HearU.

Nhấn vào đường link dưới đây:

{reset_link}

Nếu bạn không yêu cầu đổi mật khẩu, hãy bỏ qua email này.

HearU Team
"""

        mail.send(msg)

        return "Liên kết đặt lại mật khẩu đã được gửi đến email."

    return render_template("forgot_password.html")


@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):

    try:

        email = serializer.loads(
            token,
            salt="reset-password",
            max_age=1800
        )

    except Exception:

        return "Liên kết không hợp lệ hoặc đã hết hạn."

    if request.method == "POST":

        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:

            return "Hai mật khẩu không khớp."

        if len(password) < 8:

            return "Mật khẩu phải có ít nhất 8 ký tự."

        if not re.search("[A-Z]", password):

            return "Mật khẩu phải có ít nhất 1 chữ hoa."

        if not re.search("[a-z]", password):

            return "Mật khẩu phải có ít nhất 1 chữ thường."

        if not re.search("[0-9]", password):

            return "Mật khẩu phải có ít nhất 1 số."

        hashed_password = generate_password_hash(password)

        conn = sqlite3.connect("hearu.db")
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE users
            SET password=?
            WHERE email=?
            """,
            (
                hashed_password,
                email
            )
        )

        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("reset_password.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

