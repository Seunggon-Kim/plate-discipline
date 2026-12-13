FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py ui.py ./
COPY assets assets
COPY datas datas
CMD exec gunicorn --bind :$PORT --workers 1 --threads 4 --timeout 60 app:server
