
import streamlit as st


def header_home():
    logo_url = "https://i.ibb.co/YTYGn5qV/logo.png"

    html = f"""
    <div style="
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        margin-bottom: 30px;
        margin-top: 30px;
    ">
        <img src="{logo_url}" style="height: 100px;" />

        <h1 style="
            text-align: center;
            color: #24245A;
            font-weight: 900;
            margin-top: 10px;
        ">
            SNAP<br/>CLASS
        </h1>
    </div>
    """

    st.html(html)


def header_dashboard():
    logo_url = "https://i.ibb.co/YTYGn5qV/logo.png"

    html = f"""
    <div style="
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 12px;
        margin-bottom: 20px;
    ">
        <img src="{logo_url}" style="height: 85px;" />

        <h2 style="
            color: #5865F2;
            font-weight: 900;
            margin: 0;
        ">
            SNAP<br/>CLASS
        </h2>
    </div>
    """

    st.html(html)
