FROM python:3.13-slim
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 CANTOR_DATA=/data
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY cantor_label ./cantor_label
COPY app ./app
COPY hyperprompt ./hyperprompt
# /data : disque persistant (registre + clés). Ne jamais le mettre dans l'image.
EXPOSE 8080
CMD ["python", "-m", "uvicorn", "app.serveur:app", "--host", "0.0.0.0", "--port", "8080", "--proxy-headers"]
