#fonctions de chargement du css
import streamlit as st
import base64

def load_css(css_file):
    with open(css_file) as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

#cache sidebar
def hide_sidebar():
    st.markdown("""
    <style>
    [data-testid="stSidebar"] {
        display: none;
    }
    </style>
    """, unsafe_allow_html=True)

#affiche sidebar
def show_sidebar():
    st.markdown("""
    <style>
    [data-testid="stSidebar"] {
        display: block;
    }
    </style>
    """, unsafe_allow_html=True)

#affiche l'image du background avec ou sans sidebar
def set_page_background(image_path: str, show: bool):
    with open(image_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()

    st.markdown(
        f"""
        <style>
        [data-testid="stAppViewContainer"] {{
            background-image: url("data:image/png;base64,{encoded}");
        }}
        </style>
        """,
        unsafe_allow_html=True
    )
    if show:
        show_sidebar()
    else:
        hide_sidebar()

def set_banner():
    st.markdown(
        """
        <div class="cinv-banner">
            <h1>LAISSEZ-VOUS GUIDER<br/>VERS VOTRE PROCHAIN CHEF-D’ŒUVRE</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )