FROM python:3.10-slim

WORKDIR /app

# copy the app files (we expect them in files/ as in the original exercise)
COPY files/requirements.txt ./requirements.txt
COPY files/main.py ./main.py

# install system deps needed for mysqlclient, then install python deps
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc default-libmysqlclient-dev build-essential \
    && pip install --no-cache-dir -r requirements.txt \
    && apt-get purge -y --auto-remove gcc build-essential \
    && rm -rf /var/lib/apt/lists/*

EXPOSE 8000

CMD ["uvicorn", "main:server", "--host", "0.0.0.0", "--port", "8000"]
