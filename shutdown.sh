#!/bin/bash

echo "=============================="
echo "🔻 停止 RAG 全部服务"
echo "=============================="

# 1. 停 semantic_chunk
echo "➡️ 关闭 semantic_chunk.py ..."
pkill -f "semantic_chunk.py"
sleep 1

# 2. 停 vLLM
echo "➡️ 关闭 vLLM ..."
pkill -f "vllm serve"
sleep 1

# 3. 停 uvicorn
echo "➡️ 关闭 uvicorn ..."
pkill -f "uvicorn server:app"
sleep 1

# 4. 停 streamlit
echo "➡️ 关闭 streamlit ..."
pkill -f "streamlit run app.py"
sleep 1

# 5. 停 MongoDB
echo "➡️ 关闭 MongoDB ..."
pkill -f "mongod"
sleep 1

echo "=============================="
echo "✅ 所有服务已关闭"
echo "=============================="
