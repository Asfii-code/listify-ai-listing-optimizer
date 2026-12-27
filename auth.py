import streamlit as st

def logout():
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.user_email = None
    st.session_state.page = "Dashboard"
