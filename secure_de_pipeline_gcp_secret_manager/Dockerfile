FROM python:3.11-slim

WORKDIR /opt/project

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY dags ./dags

ENV PYTHONPATH=/opt/project/app

CMD ["python", "app/pipeline.py"]
