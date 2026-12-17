FROM mcr.microsoft.com/playwright/python:v1.65.3-noble@sha256:59cd210e49bfff2705f50a78ee85563b73f2e2f8875808533c69a3f8d83063f1 AS base

WORKDIR /workspace

FROM base AS dependencies

COPY requirements.txt ./

RUN python -m pip install --no-cache-dir -r requirements.txt

FROM dependencies AS runner

COPY . .

CMD ["python", "-m", "pytest", "-q", "-n", "0"]
