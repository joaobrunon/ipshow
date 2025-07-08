FROM python:3.11-slim

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Criar diretório da aplicação
WORKDIR /app

# Copiar requirements e instalar dependências Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código da aplicação
COPY web_app/ ./web_app/
COPY templates/ ./templates/

# Definir diretório de trabalho
WORKDIR /app/web_app

# Criar link simbólico para templates
RUN ln -sf /app/templates ./templates

# Expor porta
EXPOSE 8888

# Comando para executar a aplicação
CMD ["python", "app.py"]