#!/bin/bash
source /root/miniconda3/etc/profile.d/conda.sh
conda activate rag
chmod +x mongodb-7.0.20/bin/mongod
chmod +x log
sudo dpkg -i -q libssl1.1_*.deb >/dev/null 2>&1


export PYTHONPATH=$PYTHONPATH:$PWD
export HF_ENDPOINT=https://hf-mirror.com

# https://console.volcengine.com/ark/region:ark+cn-beijing/apiKey
export DOUBAO_API_KEY="" # 设置DOUBAO/DEEPSEEK/GPT4 API_KEY
export DOUBAO_BASE_URL="https://ark.cn-beijing.volces.com/api/v3" # 设置BASE_URL
export DOUBAO_MODEL_NAME="doubao-seed-1-6-250615" # 设置模型名

# 创建软链接
mkdir -p /root/autodl-fs/teleRag/data
rm -rf /root/autodl-fs/teleRag/data/saved_images
ln -s "$(pwd)/data/saved_images" /root/autodl-fs/teleRag/data/saved_images

# 检查模型目录是否存在，不存在则下载 
if [ ! -d "/root/autodl-tmp/teleRag/models/AI-ModelScope/m3e-base" ]; then 
    modelscope download --model AI-ModelScope/m3e-base --local_dir /root/autodl-tmp/teleRag/models/AI-ModelScope/m3e-base 
fi
if [ ! -d "/root/autodl-tmp/teleRag/models/BAAI/bge-m3" ]; then 
    modelscope download --model BAAI/bge-m3 --local_dir /root/autodl-tmp/teleRag/models/BAAI/bge-m3 
fi
if [ ! -d "/root/autodl-tmp/teleRag/models/Qwen/qwen3_lora_tele_sft_int4" ]; then 
    modelscope download --model shenyedepisa/qwen3_8b_lora_tele_sft_int4_tele --local_dir /root/autodl-tmp/teleRag/models/Qwen/qwen3_lora_tele_sft_int4
fi
if [ ! -d "/root/autodl-tmp/teleRag/models/reranker_ckpt/checkpoint_0" ]; then 
    modelscope download --model shenyedepisa/bge_reranker_tele --local_dir /root/autodl-tmp/teleRag/models/reranker_ckpt/checkpoint_0
fi
# 启动语义切分服务
nohup python src/server/semantic_chunk.py > log/semantic_chunk.log 2>&1 &
sleep 10

# 启动LLM总结服务
nohup vllm serve /root/autodl-tmp/teleRag/models/Qwen/qwen3_lora_tele_sft_int4 --max-model-len 8192 --gpu-memory-utilization 0.7 > log/qwen3-8b.log 2>&1 &
sleep 20

# 启动mongodb
mongodb-7.0.20/bin/mongod --port=27017 --dbpath=/root/autodl-tmp/teleRag/data/mongodb/data --logpath=/root/autodl-tmp/teleRag/data/mongodb/log/mongodb.log --bind_ip=0.0.0.0 --fork

# 启动服务器 

sleep 10
nohup uvicorn server:app --host 0.0.0.0 --port 8080 > log/uvicorn.log 2>&1 & 

sleep 10 
# 启动 streamlit 
nohup streamlit run app.py --server.port 8501 --server.address 0.0.0.0 > log/streamlit.log 2>&1 &