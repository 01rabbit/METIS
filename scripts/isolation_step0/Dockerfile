# Image for the #244 step-0 feasibility probe (docs/plans/2026-12-01-isolated-evaluation.md).
# Built from this directory only: no METIS checkout, state or knowledge goes into it.
FROM debian:bookworm-slim
ARG CLAUDE_CODE_VERSION=latest
RUN apt-get update -q && apt-get install -y -q --no-install-recommends \
        ca-certificates nodejs npm python3 socat iproute2 \
    && npm install -g "@anthropic-ai/claude-code@${CLAUDE_CODE_VERSION}" \
    && npm cache clean --force && rm -rf /var/lib/apt/lists/* /root/.npm \
    && useradd -m -u 10001 solver
COPY gateway.py probe.py /opt/step0/
USER 10001
WORKDIR /home/solver
