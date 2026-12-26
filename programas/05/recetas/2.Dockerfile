FROM python:3.14-slim
COPY . .
CMD ["python", "notas.py"]
