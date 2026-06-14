FROM python:3.12-slim-bookworm

# Instala dependências de sistema
# ffmpeg: extração de frames real
# libgl1 + libglib2.0-0: dependências de OpenCV (se necessário no futuro)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    git \
    build-essential \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Para instalar COLMAP real em GPU: descomente abaixo e use imagem CUDA
# RUN apt-get install -y colmap

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/data /app/uploads /app/artifacts

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
