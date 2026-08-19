# Môi trường cố định để tái lập kết quả mô phỏng.
#
#   docker build -t stackelberg .
#   docker run --rm -v "$PWD/out:/app/out" stackelberg
#
# Mặc định chạy toàn bộ pipeline và ghi kết quả vào /app/out (mount ra ngoài để lấy).
# Chạy test thay vì mô phỏng:
#   docker run --rm stackelberg pytest
FROM python:3.12-slim

# MPLBACKEND=Agg để matplotlib không cần GUI; PYTHONDONTWRITEBYTECODE giữ image gọn.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    MPLBACKEND=Agg \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Copy phần khai báo trước để tận dụng cache layer khi chỉ code thay đổi.
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --upgrade pip && pip install -e ".[dev]"

COPY tests ./tests
COPY docs ./docs

RUN mkdir -p /app/out

CMD ["python", "-m", "stackelberg", "--all", \
     "--figures-dir", "/app/out/figures", \
     "--results-dir", "/app/out/results"]
