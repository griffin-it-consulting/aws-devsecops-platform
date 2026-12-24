FROM cgr.dev/chainguard/python:latest@sha256:e4f5806c31dcca9ad007ed4a938c2631db164e0e8947a20e086607ca772c668f
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY --chown=65532:65532 src/app.py /app/app.py
USER 65532:65532
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=4s CMD ["/usr/bin/python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=2)"]
ENTRYPOINT ["/usr/bin/python"]
CMD ["/app/app.py"]
