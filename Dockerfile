FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt requirements-optional.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-optional.txt
COPY app.py engine.py analytics.py v4.py v41.py ./
COPY static ./static
RUN mkdir -p /data
ENV DB_PATH=/data/krikbuzz_final.db
EXPOSE 8000
CMD ["python","-m","uvicorn","app:app","--host","0.0.0.0","--port","8000"]
