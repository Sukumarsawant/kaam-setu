FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt requirements-dev.txt requirements-ocr.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt \
 && pip install --no-cache-dir --no-deps -r requirements-ocr.txt
COPY kaamsetu kaamsetu
COPY web web
COPY tests tests
COPY eval eval
# The tests run during the build, so a broken image never gets built.
RUN python -m pytest -q -p no:cacheprovider && useradd -m kaamsetu
USER kaamsetu
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/status')"
CMD ["uvicorn", "kaamsetu.api:app", "--host", "0.0.0.0", "--port", "8000"]
