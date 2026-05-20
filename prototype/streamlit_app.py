"""
Optional Streamlit rapid prototype for Do It For Me.
Run: pip install streamlit requests && streamlit run streamlit_app.py
"""

import os

import requests
import streamlit as st

API = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Do It For Me", page_icon="✨", layout="wide")
st.title("Do It For Me — Streamlit Prototype")

with st.sidebar:
    email = st.text_input("Email", value="demo@doitforme.app")
    password = st.text_input("Password", type="password", value="demo12345")
    if st.button("Login"):
        r = requests.post(f"{API}/api/v1/auth/login", json={"email": email, "password": password})
        if r.ok:
            st.session_state["token"] = r.json()["data"]["access_token"]
            st.success("Logged in")
        else:
            st.error(r.text)

prompt = st.text_area(
    "What should I do?",
    placeholder="Schedule a meeting tomorrow and email the client",
)
if st.button("Run Workflow") and prompt:
    token = st.session_state.get("token")
    if not token:
        st.warning("Login first")
    else:
        r = requests.post(
            f"{API}/api/v1/workflows",
            json={"prompt": prompt},
            headers={"Authorization": f"Bearer {token}"},
            timeout=120,
        )
        if r.ok:
            st.json(r.json())
        else:
            st.error(r.text)
