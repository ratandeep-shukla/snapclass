import base64
from pathlib import Path
import streamlit as st


def get_base64_image(image_path):
  img_bytes = Path(image_path).read_bytes()
  encoded = base64.b64encode(img_bytes).decode()
  return f"data:image/png;base64,{encoded}"


def footer_home():
  # Replace 'ratandeep_logo.png' with the actual path to your saved image
  logo_data = get_base64_image("ratandeep_logo.png")

  st.markdown(
      f"""
        <div style="margin-top:2rem; display:flex; gap:6px; justify-content:center; align-items:center;">
            <p style="font-weight:bold; color:white; margin:0;">Created with ❤️ by</p>  
            <img src='{logo_data}' style='max-height:25px;' />
        </div>
    """,
      unsafe_allow_html=True,
  )


def footer_dashboard():
  # Replace 'ratandeep_logo.png' with the actual path to your saved image
  logo_data = get_base64_image("ratandeep_logo.png")

  st.markdown(
      f"""
        <div style="margin-top:2rem; display:flex; gap:6px; justify-content:center; align-items:center;">
            <p style="font-weight:bold; color: #24245A !important; margin:0;">Created with ❤️ by</p>  
            <img src='{logo_data}' style='max-height:25px;' />
        </div>
    """,
      unsafe_allow_html=True,
  )