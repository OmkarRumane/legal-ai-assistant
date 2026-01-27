import streamlit as st


def render_sidebar():
    st.sidebar.title("📂 Navigation")
    st.sidebar.markdown(
        """
        - Upload Documents  
        - Analyze Contracts  
        - Risk Reports  
        """
    )
