import streamlit as st
import mysql.connector
from datetime import datetime
from dotenv import load_dotenv
import smtplib
import os
from email.mime.text import MIMEText
import random
from sports import cricket, football, basketball, volleyball, kabaddi

load_dotenv()
db_host = os.getenv("DB_HOST")
db_username = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
db_name = os.getenv("DB_NAME")
sender_email = os.getenv("SENDER_EMAIL")
sender_password = os.getenv("SENDER_PASSWORD")

# --- MySQL Connection ---
con = mysql.connector.connect(
    host=db_host,
    user=db_username,
    password=db_password,
    database=db_name
)
cursor = con.cursor()# --- Helper Function: Send OTP Email ---
def send_otp_email(email, otp):
    msg = MIMEText(f"Your OTP is {otp}. It will expire in 5 minutes.")
    msg["Subject"] = "Your OTP Verification Code"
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
def update_password(email, new_password):
    cursor.execute("UPDATE users SET password=%s WHERE email=%s", (new_password, email))
    con.commit()
def logout_user():
    st.session_state["logged_in"] = False
    st.session_state["user_name"] = ""
def trigger_rerun():
    if "refresh" not in st.session_state:
        st.session_state["refresh"] = False
    st.session_state["refresh"] = not st.session_state["refresh"]
# --- Main App ---
def main():
    st.set_page_config(page_title="🏆 Multi-Sports Dashboard", layout="centered")
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
    if "user_name" not in st.session_state:
        st.session_state["user_name"] = ""
    if "page" not in st.session_state:
        st.session_state["page"] = "signup"
    if "refresh" not in st.session_state:
        st.session_state["refresh"] = False
    if not st.session_state["logged_in"]:
        menu = ["Signup", "Login"]
        default_index = 0 if st.session_state["page"] == "signup" else 1
        choice = st.sidebar.selectbox("Menu", menu, index=default_index)
        # SIGNUP SECTION WITH OTP
        if choice == "Signup":
            st.subheader("Create a new account")
            if "otp_sent" not in st.session_state:
                st.session_state["otp_sent"] = False
            if "otp_code" not in st.session_state:
                st.session_state["otp_code"] = None
            if "temp_user" not in st.session_state:
                st.session_state["temp_user"] = {}
            if not st.session_state["otp_sent"]:
                fname = st.text_input("First Name")
                lname = st.text_input("Last Name")
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                terms = st.checkbox("Agree to terms and conditions")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Send OTP"):
                        if not (fname and lname and email and password):
                            st.error("Please fill all fields")
                        elif not terms:
                            st.error("You must agree to terms")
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
                                st.success("✅ OTP sent! Check your email.")
                            else:
                                st.error("❌ Failed to send OTP.")

                with col2:
                    if st.button("Already have an account? Login"):
                        st.session_state["page"] = "login"
                        trigger_rerun()

            else:
                st.info(f"OTP sent to {st.session_state['temp_user']['email']}")
                entered_otp = st.text_input("Enter OTP")
                if st.button("Verify & Register"):
                    if (datetime.now() - st.session_state["otp_time"]).seconds > 300:
                        st.error("OTP expired.")
                    elif str(entered_otp) == str(st.session_state["otp_code"]):
                        u = st.session_state["temp_user"]
                        success = register_user(u["fname"], u["lname"], u["email"], u["password"])
                        if success:
                            st.success("Account created! Redirecting to login...")
                            st.session_state["otp_sent"] = False
                            st.session_state["page"] = "login"
                            trigger_rerun()
                        else:
                            st.error("Email already exists.")
                    else:
                        st.error("Invalid OTP")
                if st.button("Resend OTP"):
                    otp = random.randint(100000, 999999)
                    if send_otp_email(st.session_state["temp_user"]["email"], otp):
                        st.session_state["otp_code"] = otp
                        st.session_state["otp_time"] = datetime.now()
                        st.success("📧 New OTP sent!")
        # LOGIN SECTION
        elif choice == "Login":
            st.subheader("Login to your account")
            if "reset_mode" not in st.session_state:
                st.session_state["reset_mode"] = False
            if not st.session_state["reset_mode"]:
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                col1, col2 = st.columns(2)
                with col1: 
                    if st.button("Login"):
                        user = login_user(email, password)
                        if user:
                            st.session_state["logged_in"] = True
                            st.session_state["user_name"] = user[1]
                            st.success(f"Welcome {user[1]}!")
                            st.success("Click on Login...")
                            trigger_rerun()
                        else:
                            st.error("Invalid email or password") 
                    if st.button("Forgot Password?"):
                        st.session_state["reset_mode"] = True
                        trigger_rerun()
                with col2:
                    if st.button("You didn't have an account? signup"):
                        st.session_state["page"] = "signup"
                        trigger_rerun()
            # PASSWORD RESET SECTION
            else:
                st.subheader("Reset Password")
                if "reset_email" not in st.session_state:
                    st.session_state["reset_email"] = ""
                if "reset_otp_sent" not in st.session_state:
                    st.session_state["reset_otp_sent"] = False
                if "reset_otp" not in st.session_state:
                    st.session_state["reset_otp"] = None
                if not st.session_state["reset_otp_sent"]:
                    email = st.text_input("Enter your registered email")
                    if st.button("Send OTP"):
                        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
                        user = cursor.fetchone()
                        if user:
                            otp = random.randint(100000, 999999)
                            if send_otp_email(email, otp):
                                st.session_state["reset_otp_sent"] = True
                                st.session_state["reset_email"] = email
                                st.session_state["reset_otp"] = otp
                                st.session_state["otp_time"] = datetime.now()
                                st.success("✅ OTP sent to your email!")
                                st.success("✅ Click on Send OTP...")
                            else:
                                st.error("Failed to send OTP.")
                        else:
                            st.error("Email not registered.")
                else:
                    entered_otp = st.text_input("Enter OTP")
                    new_pass = st.text_input("Enter New Password", type="password")

                    if st.button("Verify & Reset Password"):
                        if (datetime.now() - st.session_state["otp_time"]).seconds > 300:
                            st.error("⚠️ OTP expired.")
                        elif str(entered_otp) == str(st.session_state["reset_otp"]):
                            update_password(st.session_state["reset_email"], new_pass)
                            st.success("✅ Password updated successfully! Redirecting to login...")
                            st.success("✅ Click on Verify and Register...")
                            st.session_state["reset_mode"] = False
                            st.session_state["page"] = "login"
                            st.session_state["reset_otp_sent"] = False
                            trigger_rerun()
                        else:
                            st.error("Invalid OTP")
                    if st.button("Cancel"):
                        st.session_state["reset_mode"] = False
                        trigger_rerun()
    # MAIN SPORTS DASHBOARD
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
if __name__ == "__main__":
    main()
