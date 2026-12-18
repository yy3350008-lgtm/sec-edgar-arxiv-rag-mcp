FROM python:3.12-slim
LABEL io.modelcontextprotocol.server.name="io.github.yy3350008-lgtm/sec-edgar-arxiv-rag-mcp"
LABEL org.opencontainers.image.source="https://github.com/yy3350008-lgtm/sec-edgar-arxiv-rag-mcp"
LABEL org.opencontainers.image.description="Zero-dependency MCP Server & CLI for SEC EDGAR 10-K/10-Q/8-K XBRL Filings and arXiv/PubMed Paper RAG"
LABEL org.opencontainers.image.licenses="MIT"

WORKDIR /app
COPY pyproject.toml README.md LICENSE sec_arxiv_rag_mcp.py ./
COPY examples ./examples

ENV PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8

RUN useradd --create-home --shell /bin/sh mcpuser && chown -R mcpuser:mcpuser /app
USER mcpuser

ENTRYPOINT ["python3", "/app/sec_arxiv_rag_mcp.py", "mcp"]
