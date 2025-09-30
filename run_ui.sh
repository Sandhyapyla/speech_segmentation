#!/bin/bash
source venv/bin/activate
exec streamlit run ui/app.py --server.port 8501 --server.headless true

