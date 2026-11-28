

FROM python:3.13.15-slim

WORKDIR /app

RUN pip install --no-cache-dir --upgrade pip \
    --timeout 120 \
    --retries 5
    
ENV HF_HOME=/app/huggingface

COPY requirements.txt .

# Install CPU version of PyTorch
RUN pip install --no-cache-dir \
    --timeout=120 \
    --retries=5 \
    torch \
    --index-url https://download.pytorch.org/whl/cpu

# Install backend dependencies
RUN pip install --no-cache-dir \
    --timeout=120 \
    --retries=5 \
    -r requirements.txt

COPY . .

# Download the embedding model during image build
RUN python -c "from langchain_huggingface import HuggingFaceEmbeddings; HuggingFaceEmbeddings(model_name='HarishMaths/Hotel-Policy-Embedding', model_kwargs={'device':'cpu'}, encode_kwargs={'normalize_embeddings':True})"

ENV TRANSFORMERS_OFFLINE=1
ENV HF_HUB_OFFLINE=1

EXPOSE 7860

CMD ["gunicorn", "-w", "1", "--timeout", "120", "-b", "0.0.0.0:7860", "app:rag_api"]
