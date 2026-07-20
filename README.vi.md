# Python JSON API Server

> Language / Ngôn ngữ: [English](README.md) | **Tiếng Việt**

API REST tương thích JSONPlaceholder, xây dựng bằng FastAPI, SQLAlchemy và Redis.

## Bắt đầu nhanh

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

## Kiểm thử

```bash
pytest -v
```
