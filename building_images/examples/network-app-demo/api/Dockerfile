# FROM python:3.9-slim

# WORKDIR /app

# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt

# COPY app.py .

# HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
#   CMD curl -f http://localhost:5000/api/status || exit 1

# CMD ["python", "app.py"]
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .

# Force clean pip install
RUN pip uninstall -y werkzeug flask flask-cors
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]