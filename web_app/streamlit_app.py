import sys, os

# --- Fix for Streamlit Cloud imports ---
# This ensures Python can find the "core" module when running in Streamlit Cloud
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, ".."))  # go up one level
sys.path.insert(0, project_root)

from core import data_loader, chart_generator, export_manager, config_manager

# data_viz_app/web_app/streamlit_app.py

import streamlit as st
import pandas as pd
from core import data_loader, chart_generator, export_manager
import io
import matplotlib.pyplot as plt

st.set_page_config(page_title="Data Visualization Web App", layout="wide")

st.title("📊 Data Visualization Web App (Streamlit Version)")
st.write("Upload your dataset, select a chart type, and generate publication-quality visuals.")

uploaded_file = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"])

df = None
if uploaded_file:
    if uploaded_file.name.endswith(".csv"):
        df = data_loader.load_csv(uploaded_file)
    else:
        df = data_loader.load_excel(uploaded_file)

if df is not None:
    st.success("✅ Data loaded successfully!")
    st.dataframe(df.head())

    chart_type = st.selectbox("Chart Type", ["line", "bar", "histogram", "pie"])
    x_col = st.selectbox("X-axis Column", df.columns)
    y_col = None
    if chart_type != "histogram":
        y_col = st.selectbox("Y-axis Column", df.columns)

    color = st.color_picker("Pick a Color", "#1f77b4")
    style = st.selectbox("Seaborn Style", ["whitegrid", "darkgrid", "white", "ticks", "dark"])
    title = st.text_input("Chart Title", f"My {chart_type.capitalize()} Chart")

    # Plot Button
    if st.button("Generate Chart"):
        fig, ax = plt.subplots()
        if chart_type == "line":
            chart_generator.plot_line(ax, df, x_col, y_col, title=title, color=color, style=style)
        elif chart_type == "bar":
            chart_generator.plot_bar(ax, df, x_col, y_col, title=title, color=color, style=style)
        elif chart_type == "histogram":
            chart_generator.plot_histogram(ax, df, x_col, title=title, color=color, style=style)
        elif chart_type == "pie":
            chart_generator.plot_pie(ax, df, x_col, y_col, title=title, style=style)

        st.pyplot(fig)

        # Save options
        st.subheader("💾 Export Options")
        export_format = st.selectbox("Select Format", ["png", "pdf", "jpeg", "tiff"])
        if st.button("Download Chart"):
            buf = io.BytesIO()
            fig.savefig(buf, format=export_format, bbox_inches="tight")
            st.download_button(
                label=f"Download {export_format.upper()}",
                data=buf.getvalue(),
                file_name=f"chart.{export_format}",
                mime=f"image/{export_format}"
            )
