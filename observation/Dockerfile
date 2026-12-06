FROM python:3.13.15-slim-bookworm@sha256:2325bb286ec344af3e5898cc224b5844e2707ac6e26b1632516fd3edc84a5e26

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt \
    && python -m pip check \
    && mkdir -m 0700 -p /var/lib/oe6-observation \
    && chown -R 10001:10001 /app /var/lib/oe6-observation

COPY --chown=10001:10001 app.py ./app.py
USER 10001:10001

CMD ["python", "app.py", "collector"]
