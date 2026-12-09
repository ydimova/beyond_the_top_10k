# Environment for the artifact of "Beyond the Top 10k" (PoPETs 2027).
# The image contains no credentials: mount your Google Cloud key at runtime (see ARTIFACT-APPENDIX.md).
FROM python:3.12.3-slim@sha256:afc139a0a640942491ec481ad8dda10f2c5b753f5c969393b12480155fe15a63

WORKDIR /artifact
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# downloads/ is mounted from the host so that the one-time download survives the container
CMD ["python", "run.py", "list"]
