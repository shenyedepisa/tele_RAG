# Tele RAG

### Installation

##### cuda=12.8, python=3.12

```bash
conda create -n rag python=3.12
conda activate rag
```

##### torch=2.8

```bash
pip install torch==2.8.0 torchvision==0.23.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128 
```

##### Install Packages

```bash
pip install -r requirements.txt
```

### Run

##### start

```bash
bash ./ini.sh
```

localhost:8501 (configure port forwarding)

##### run local

```bash
bash ./ini_local.sh
```

##### stop

```bash
bash ./shutdown.sh
```

