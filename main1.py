import streamlit as st
import mysql.connector
from datetime import datetime
from sports import cricket, football, basketball, volleyball, kabaddi

# --- MySQL Connection ---
con = mysql.connector.connect(
    host="localhost",
    user="root",
    password="mam@9014",
    database="login"
)
cursor = con.cursor()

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
    st.set_page_config(page_title="🏆 Multi-Sports Dashboard with Login", layout="centered")
    # Initialize session state
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
    if "user_name" not in st.session_state:
        st.session_state["user_name"] = ""
    if "refresh" not in st.session_state:
        st.session_state["refresh"] = False

    if not st.session_state["logged_in"]:
        menu = ["Signup", "Login"]
        choice = st.sidebar.selectbox("Menu", menu)

        if choice == "Signup":
            st.subheader("Create a new account")
            fname = st.text_input("First Name", key="signup_fname")
            lname = st.text_input("Last Name", key="signup_lname")
            email = st.text_input("Email", key="signup_email")
            password = st.text_input("Password", type="password", key="signup_password")
            terms = st.checkbox("Agree to terms and conditions", key="signup_terms")

            if st.button("Sign Up"):
                if not (fname and lname and email and password):
                    st.error("Please fill all fields")
                elif not terms:
                    st.error("You must agree to terms and conditions")
                else:
                    success = register_user(fname, lname, email, password)
                    if success:
                        st.success("Signup successful! Please login now.")
                    else:
                        st.error("Email already registered. Please login or use another email.")

        elif choice == "Login":
            st.subheader("Login to your account")
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")

            if st.button("Login"):
                user = login_user(email, password)
                if user:
                    st.session_state["logged_in"] = True
                    st.session_state["user_name"] = user[1]  # Assuming user[1] is first name
                    st.success(f"Welcome {user[1]}!")
                    trigger_rerun()  # <-- Workaround instead of experimental_rerun()
                else:
                    st.error("Invalid email or password")

    else:
        st.sidebar.write(f"Logged in as: {st.session_state['user_name']}")
        if st.sidebar.button("Logout"):
            logout_user()
            trigger_rerun()  # <-- Workaround instead of experimental_rerun()

        sport = st.sidebar.selectbox(
            "Select a Sport",
            ("Cricket", "Football", "Basketball", "Volleyball", "Kabaddi")
        )

        # Call the sport function based on selection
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

