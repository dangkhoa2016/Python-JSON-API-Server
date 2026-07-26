# Python JSON API Server

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![CI](https://github.com/dangkhoa2016/Python-JSON-API-Server/actions/workflows/ci.yml/badge.svg)](https://github.com/dangkhoa2016/Python-JSON-API-Server/actions/workflows/ci.yml)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Release](https://img.shields.io/github/v/release/dangkhoa2016/Python-JSON-API-Server)](https://github.com/dangkhoa2016/Python-JSON-API-Server/releases/tag/v1.0.0)
[![GHCR](https://github.com/dangkhoa2016/Python-JSON-API-Server/actions/workflows/publish-docker-images.yml/badge.svg)](https://github.com/dangkhoa2016/Python-JSON-API-Server/actions/workflows/publish-docker-images.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> 🌐 Language / Ngôn ngữ: [English](README.md) | **Tiếng Việt**

REST API bất đồng bộ, có thể tự triển khai, dành cho phát triển frontend, xây dựng nguyên mẫu, kiểm thử tích hợp API và nghiên cứu kỹ thuật backend. Dự án sử dụng **FastAPI**, **SQLAlchemy** bất đồng bộ, SQLite và Redis tùy chọn để cung cấp CRUD có lưu trữ bền vững, truy vấn linh hoạt, quản trị cấu hình, giới hạn tần suất truy cập và nhật ký HTTP có cấu trúc.

**Phạm vi sử dụng:** Các endpoint CRUD ghi dữ liệu không yêu cầu xác thực. Chỉ dùng dữ liệu giả lập hoặc không nhạy cảm; kiểm soát truy cập mạng trước khi mở ra ngoài máy cục bộ.

[Bắt đầu nhanh](#bắt-đầu-nhanh) · [Docker](#docker) · [Kiến trúc](#kiến-trúc) · [API](#api-endpoints) · [Cấu hình](#cấu-hình) · [Nhật ký HTTP](#nhật-ký-http) · [Kiểm thử](#kiểm-thử) · [Tài liệu](#tài-liệu)

## Chọn phiên bản phù hợp

| Dự án | Stack | Giao diện | Phản hồi danh sách |
|---|---|---|---|
| [Node.js](https://github.com/dangkhoa2016/Nodejs-JSON-API-Server) | Node.js / SQLite | Không | JSON array |
| [Python](https://github.com/dangkhoa2016/Python-JSON-API-Server) | FastAPI / SQLite | Swagger / ReDoc | JSON array |
| [Dashboard UI](https://github.com/dangkhoa2016/JSON-API-Server-With-Dashboard-UI) | Hono / SQLite | Vue 3 | `{ data, total }` |

## Điểm nổi bật

- **FastAPI + async SQLAlchemy** — Nền tảng Python bất đồng bộ với schema Pydantic có kiểm tra kiểu và tài liệu OpenAPI tự động.
- **Rate limiting đa tầng** — Hai tầng dự phòng: Redis (Lua nguyên tử) → in-memory (LRU, 10k mục). Circuit breaker, xác định IP máy khách qua proxy tin cậy theo CIDR, và thời gian chặn tăng dần.
- **Docker sẵn sàng** — Multi-stage build, **user không phải root**, tự động setup DB khi khởi động, file `.env` bị loại trừ. Dữ liệu SQLite được lưu trữ trong Docker volume.
- **Cấu hình runtime** — Cập nhật cài đặt rate-limit và Redis qua admin API và lưu vào cơ sở dữ liệu; có hiệu lực ngay trong worker xử lý yêu cầu. Các worker khác cần nạp lại cấu hình.
- **Xác thực quản trị** — Mật khẩu admin được hash bằng argon2, kết quả được cache 5s TTL và 1k mục LRU. Body request CRUD giới hạn 1 MB.
- **Nhật ký HTTP có cấu trúc** — Bản ghi JSON ra stdout cho phương thức, đường dẫn, trạng thái và thời gian xử lý.
- **Xóa cascade** — Xóa user sẽ xóa posts, albums, và todos. Xóa post sẽ xóa comments. Xóa album sẽ xóa photos.
