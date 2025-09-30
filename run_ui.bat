@echo off
call venv\Scripts\activate
streamlit run ui/app.py --server.port 8501 --server.headless true

