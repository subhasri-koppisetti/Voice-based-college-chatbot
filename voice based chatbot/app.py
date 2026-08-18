from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify

import mysql.connector

from werkzeug.security import generate_password_hash, check_password_hash

from pdf_knowledge import find_answer

app = Flask(__name__)

app.secret_key = "college_enquiry_chatbot_secret"


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_db_connection():

    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="MYSQL_Password",
        database="register"
    )


# ==========================================
# HOME
# ==========================================

@app.route("/")
def home():

    if "user" in session:
        return redirect(url_for("chatbot"))

    return redirect(url_for("login"))


# ==========================================
# REGISTER
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        if not name or not email or not password:

            flash("Please fill all the fields.")

            return redirect(url_for("register"))


        try:

            connection = get_db_connection()

            cursor = connection.cursor()


            # Check existing email

            cursor.execute(
                "SELECT email FROM users WHERE email = %s",
                (email,)
            )

            existing_user = cursor.fetchone()


            if existing_user:

                cursor.close()
                connection.close()

                flash("Email already registered.")

                return redirect(url_for("register"))


            # Encrypt password

            hashed_password = generate_password_hash(password)


            cursor.execute(
                """
                INSERT INTO users
                (name, email, password)
                VALUES (%s, %s, %s)
                """,
                (name, email, hashed_password)
            )


            connection.commit()

            cursor.close()

            connection.close()


            flash("Registration successful! Please login.")

            return redirect(url_for("login"))


        except Exception as e:

            print("DATABASE ERROR:", e)

            flash("Database connection error.")

            return redirect(url_for("register"))


    return render_template("register.html")


# ==========================================
# LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")

        password = request.form.get("password")


        try:

            connection = get_db_connection()

            cursor = connection.cursor(dictionary=True)


            cursor.execute(
                "SELECT * FROM users WHERE email = %s",
                (email,)
            )


            user = cursor.fetchone()


            cursor.close()

            connection.close()


            if user and check_password_hash(
                user["password"],
                password
            ):

                session["user"] = user["name"]

                session["email"] = user["email"]


                return redirect(
                    url_for("chatbot")
                )


            flash("Invalid email or password.")


        except Exception as e:

            print("DATABASE ERROR:", e)

            flash("Database connection error.")


    return render_template("login.html")


# ==========================================
# CHATBOT PAGE
# ==========================================

@app.route("/chatbot")
def chatbot():

    if "user" not in session:

        return redirect(
            url_for("login")
        )


    return render_template(
        "chatbot.html",
        name=session["user"]
    )


# ==========================================
# CHATBOT API
# ==========================================
@app.route("/ask", methods=["POST"])
def ask():

    if "user" not in session:
        return jsonify({
            "answer": "Please login first."
        })

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "answer": "No question received."
        })

    question = (
        data.get("question")
        or data.get("message")
        or data.get("text")
        or ""
    ).strip()

    if not question:
        return jsonify({
            "answer": "Please ask a question."
        })

    print("QUESTION:", question)

    answer = find_answer(question)

    print("ANSWER:", answer)

    return jsonify({
        "answer": answer
    })
    # CHATBOT RESPONSES
    # ======================================

    if "hello" in question or "hi" in question:

        answer = (
            f"Hello {session['user']}! "
            "Welcome to the College Enquiry Chatbot. "
            "How can I help you?"
        )


    elif "admission" in question:

        answer = (
            "Admissions are available for various "
            "undergraduate and postgraduate programs. "
            "Please contact the admission office for "
            "complete admission details."
        )


    elif "course" in question or "courses" in question:

        answer = (
            "The college offers various programs including "
            "Computer Science Engineering, Electronics, "
            "Electrical Engineering, Mechanical Engineering "
            "and Civil Engineering."
        )


    elif "computer science" in question or "cse" in question:

        answer = (
            "Computer Science Engineering covers programming, "
            "data structures, databases, artificial intelligence, "
            "machine learning and software development."
        )


    elif "fee" in question or "fees" in question:

        answer = (
            "For current tuition fee details, please contact "
            "the college admission office."
        )


    elif "hostel" in question:

        answer = (
            "Yes, hostel facilities are available for students. "
            "Please contact the hostel administration for "
            "availability and fee details."
        )


    elif "placement" in question or "placements" in question:

        answer = (
            "The college has a dedicated placement cell that "
            "organizes recruitment drives, training programs "
            "and placement opportunities."
        )


    elif "library" in question:

        answer = (
            "The college library provides textbooks, "
            "reference books, journals and digital resources."
        )


    elif "department" in question:

        answer = (
            "The college has several departments including "
            "Computer Science, Electronics, Electrical, "
            "Mechanical and Civil Engineering."
        )


    elif "location" in question or "address" in question:

        answer = (
            "Please contact the college administration "
            "for the complete campus address and location."
        )


    elif "thank" in question:

        answer = (
            "You're welcome! Feel free to ask me "
            "another college-related question."
        )


    else:

        answer = (
            "Sorry, I don't have information about that yet. "
            "You can ask me about admissions, courses, fees, "
            "departments, hostel, placements or library."
        )


    return jsonify({
        "answer": answer
    })


# ==========================================
# SUGGESTION
# ==========================================

@app.route("/suggestion", methods=["POST"])
def suggestion():

    if "user" not in session:

        return redirect(
            url_for("login")
        )


    message = request.form.get(
        "message"
    )


    try:

        connection = get_db_connection()

        cursor = connection.cursor()


        cursor.execute(
            """
            INSERT INTO suggestion
            (email, message)
            VALUES (%s, %s)
            """,
            (
                session["email"],
                message
            )
        )


        connection.commit()

        cursor.close()

        connection.close()


        flash(
            "Suggestion submitted successfully."
        )


    except Exception as e:

        print("DATABASE ERROR:", e)

        flash(
            "Unable to submit suggestion."
        )


    return redirect(
        url_for("chatbot")
    )


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("login")
    )


# ==========================================
# START FLASK SERVER
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True
    )