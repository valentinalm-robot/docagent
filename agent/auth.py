"""
agent/auth.py
Firebase Authentication for Streamlit.
Restricts access to @robot.com email domain.
Uses pyrebase4 for the client-side Firebase Auth flow.
"""

import streamlit as st
import os
import json

ALLOWED_DOMAIN = "robot.com"


def get_firebase_config() -> dict:
    """Load Firebase config from Streamlit secrets or environment."""
    try:
        return {
            "apiKey": st.secrets["firebase"]["apiKey"],
            "authDomain": st.secrets["firebase"]["authDomain"],
            "projectId": st.secrets["firebase"]["projectId"],
            "storageBucket": st.secrets["firebase"]["storageBucket"],
            "messagingSenderId": st.secrets["firebase"]["messagingSenderId"],
            "appId": st.secrets["firebase"]["appId"],
            "databaseURL": "",
        }
    except Exception:
        return {
            "apiKey": os.environ.get("FIREBASE_API_KEY", ""),
            "authDomain": os.environ.get("FIREBASE_AUTH_DOMAIN", ""),
            "projectId": os.environ.get("FIREBASE_PROJECT_ID", ""),
            "storageBucket": os.environ.get("FIREBASE_STORAGE_BUCKET", ""),
            "messagingSenderId": os.environ.get("FIREBASE_MESSAGING_SENDER_ID", ""),
            "appId": os.environ.get("FIREBASE_APP_ID", ""),
            "databaseURL": "",
        }


def is_allowed_email(email: str) -> bool:
    return email.strip().lower().endswith(f"@{ALLOWED_DOMAIN}")


def render_login_page():
    """Render the login UI. Returns True if authenticated."""
    st.markdown("""
    <style>
    .login-container {
        max-width: 420px; margin: 80px auto; padding: 40px;
        background: #1a1a2e; border-radius: 16px;
        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
    }
    .login-logo { color: #e94560; font-size: 28px; font-weight: 800; letter-spacing: 3px; margin-bottom: 8px; }
    .login-title { color: white; font-size: 20px; font-weight: 600; margin-bottom: 6px; }
    .login-sub { color: #a0aec0; font-size: 14px; margin-bottom: 32px; }
    .login-note { color: #6b7280; font-size: 12px; margin-top: 16px; text-align: center; }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        st.markdown('<div class="login-logo">⬡ ROBOT.COM</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-title">DocAgent O&M</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-sub">Technical documentation generator<br>for Operations & Maintenance teams</div>', unsafe_allow_html=True)

        email = st.text_input("Email", placeholder="yourname@robot.com", key="login_email")
        password = st.text_input("Password", type="password", placeholder="••••••••", key="login_password")

        if st.button("Sign In", use_container_width=True, type="primary"):
            if not email or not password:
                st.error("Please enter your email and password.")
                return False
            if not is_allowed_email(email):
                st.error(f"Access restricted to @{ALLOWED_DOMAIN} accounts only.")
                return False
            try:
                import pyrebase
                config = get_firebase_config()
                firebase = pyrebase.initialize_app(config)
                auth_client = firebase.auth()
                user = auth_client.sign_in_with_email_and_password(email, password)

                # Double-check domain after Firebase auth
                user_email = user.get("email", "")
                if not is_allowed_email(user_email):
                    st.error(f"Access restricted to @{ALLOWED_DOMAIN} accounts only.")
                    return False

                st.session_state["user"] = {
                    "email": user_email,
                    "name": user_email.split("@")[0].replace(".", " ").title(),
                    "token": user.get("idToken"),
                    "uid": user.get("localId"),
                }
                st.success("Signed in successfully!")
                st.rerun()
                return True

            except Exception as e:
                err_str = str(e)
                if "INVALID_PASSWORD" in err_str or "INVALID_LOGIN_CREDENTIALS" in err_str:
                    st.error("Invalid email or password.")
                elif "EMAIL_NOT_FOUND" in err_str:
                    st.error("No account found with this email.")
                else:
                    st.error(f"Authentication error. Please try again.")
                return False

        st.markdown('<div class="login-note">🔒 Restricted to @robot.com accounts</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    return False


def require_auth() -> dict | None:
    """
    Call at the top of every page.
    Returns user dict if authenticated, else renders login and returns None.
    """
    if "user" in st.session_state:
        return st.session_state["user"]
    render_login_page()
    return None


def logout():
    if "user" in st.session_state:
        del st.session_state["user"]
    st.rerun()
