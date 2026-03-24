#!/bin/bash
# Run the Streamlit knowledge base app using Anaconda Python
cd /home/hy/agent
export PYTHONPATH=/home/hy/agent
/home/hy/anaconda3/bin/streamlit run web/app.py \
  --server.port 8501 \
  --server.address localhost \
  "$@"
