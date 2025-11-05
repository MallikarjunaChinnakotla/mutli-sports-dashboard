import streamlit as st
import mysql.connector
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
import random
from sports import cricket, football, basketball, volleyball, kabaddi

# --- MySQL Connection ---
con = mysql.connector.connect(
    host="localhost",
    user="root",
    password="mam@9014",
    database="login"
)
cursor = con.cursor()

# --- Helper Function: Send OTP Email ---
def send_otp_email(email, otp):
    sender_email = "malli209860@gmail.com"         # Change this to your Gmail
    sender_password = "gamldptzcifbdgdb"        # <-- Use your Gmail App Password

    msg = MIMEText(f"Your OTP for registration is {otp}. It will expire in 5 minutes.")
    msg["Subject"] = "Your Email Verification OTP"
    msg["From"] = sender_email
    msg["To"] = email

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print("Error sending email:", e)
        return False


# --- User Authentication Functions ---
def register_user(fname, lname, email, password):
    try:
        cursor.execute("INSERT INTO users(fname,lname,email,password) VALUES(%s,%s,%s,%s)",
                       (fname, lname, email, password))
        con.commit()
        return True
    except mysql.connector.IntegrityError:
        return False


def login_user(email, password):
    cursor.execute("SELECT * FROM users WHERE email=%s and password=%s", (email, password))
    return cursor.fetchone()


def logout_user():
    st.session_state["logged_in"] = False
    st.session_state["user_name"] = ""


# --- Function to trigger rerun workaround ---
def trigger_rerun():
    if "refresh" not in st.session_state:
        st.session_state["refresh"] = False
    st.session_state["refresh"] = not st.session_state["refresh"]


# --- Main App ---
def main():
    st.set_page_config(page_title="🏆 Multi-Sports Dashboard with Login + OTP", layout="centered")

    # Initialize session state
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
    if "user_name" not in st.session_state:
        st.session_state["user_name"] = ""
    if "refresh" not in st.session_state:
        st.session_state["refresh"] = False
    if "page" not in st.session_state:
        st.session_state["page"] = "signup"

    if not st.session_state["logged_in"]:
        menu = ["Signup", "Login"]
        default_index = 0 if st.session_state["page"] == "signup" else 1
        choice = st.sidebar.selectbox("Menu", menu, index=default_index)

        # -----------------------------
        # SIGNUP WITH EMAIL OTP
        # -----------------------------
        if choice == "Signup":
            st.subheader("Create a new account")

            # Initialize OTP session variables
            if "otp_sent" not in st.session_state:
                st.session_state["otp_sent"] = False
            if "otp_code" not in st.session_state:
                st.session_state["otp_code"] = None
            if "temp_user" not in st.session_state:
                st.session_state["temp_user"] = {}

            if not st.session_state["otp_sent"]:
                fname = st.text_input("First Name", key="signup_fname")
                lname = st.text_input("Last Name", key="signup_lname")
                email = st.text_input("Email", key="signup_email")
                password = st.text_input("Password", type="password", key="signup_password")
                terms = st.checkbox("Agree to terms and conditions", key="signup_terms")

                if st.button("Send OTP"):
                    if not (fname and lname and email and password):
                        st.error("Please fill all fields")
                    elif not terms:
                        st.error("You must agree to terms and conditions")
                    else:
                        otp = random.randint(100000, 999999)
                        if send_otp_email(email, otp):
                            st.session_state["otp_sent"] = True
                            st.session_state["otp_code"] = otp
                            st.session_state["otp_time"] = datetime.now()
                            st.session_state["temp_user"] = {
                                "fname": fname, "lname": lname,
                                "email": email, "password": password
                            }
                            st.success("✅ OTP sent to your email! for verifying the OPT, please click on to the send opt again...")
                        else:
                            st.error("❌ Failed to send OTP. Please try again.")

            else:
                st.info(f"📧 OTP sent to {st.session_state['temp_user']['email']}")
                entered_otp = st.text_input("Enter OTP", key="verify_otp")

                if st.button("Verify & Register"):
                    # Check OTP expiry (5 minutes)
                    if (datetime.now() - st.session_state["otp_time"]).seconds > 300:
                        st.error("⚠️ OTP expired. Please resend.")
                    elif str(entered_otp) == str(st.session_state["otp_code"]):
                        u = st.session_state["temp_user"]
                        success = register_user(u["fname"], u["lname"], u["email"], u["password"])
                        if success:
                            st.success("🎉 Email verified and account created successfully! For Redirecting to login just click on to the verify and register button")
                            # Reset OTP states
                            st.session_state["otp_sent"] = False
                            st.session_state["otp_code"] = None
                            st.session_state["temp_user"] = {}

                            # Redirect to login
                            st.session_state["page"] = "login"
                            trigger_rerun()
                        else:
                            st.error("❌ Email already registered.")
                    else:
                        st.error("❌ Invalid OTP. Please try again.")

                if st.button("Resend OTP"):
                    otp = random.randint(100000, 999999)
                    if send_otp_email(st.session_state["temp_user"]["email"], otp):
                        st.session_state["otp_code"] = otp
                        st.session_state["otp_time"] = datetime.now()
                        st.success("📧 New OTP sent to your email!")
                    else:
                        st.error("Failed to resend OTP.")

        # -----------------------------
        # LOGIN SECTION
        # -----------------------------
        elif choice == "Login":
            st.subheader("Login to your account")
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")

            if st.button("Login"):
                user = login_user(email, password)
                if user:
                    st.session_state["logged_in"] = True
                    st.session_state["user_name"] = user[1]  # first name
                    st.success(f"Welcome {user[1]}!")
                    trigger_rerun()
                else:
                    st.error("Invalid email or password")

    # -----------------------------
    # MAIN SPORTS DASHBOARD
    # -----------------------------
    else:
        st.sidebar.write(f"👤 Logged in as: {st.session_state['user_name']}")
        if st.sidebar.button("Logout"):
            logout_user()
            trigger_rerun()

        sport = st.sidebar.selectbox(
            "Select a Sport",
            ("Cricket", "Football", "Basketball", "Volleyball", "Kabaddi")
        )

        if sport == "Cricket":
            cricket.c_run()
            cricket.run_cricket()
        elif sport == "Football":
            football.run()
            football.run_football()
        elif sport == "Basketball":
            basketball.run()
            basketball.run_basketball()
        elif sport == "Volleyball":
            volleyball.run()
            volleyball.run_volleyball()
        elif sport == "Kabaddi":
            kabaddi.run()
            kabaddi.run_kabaddi()


# --- Run App ---
if __name__ == "__main__":
    main()

