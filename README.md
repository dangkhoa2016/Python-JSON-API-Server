# Python JSON API Server

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![CI](https://github.com/dangkhoa2016/Python-JSON-API-Server/actions/workflows/ci.yml/badge.svg)](https://github.com/dangkhoa2016/Python-JSON-API-Server/actions/workflows/ci.yml)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Release](https://img.shields.io/github/v/release/dangkhoa2016/Python-JSON-API-Server)](https://github.com/dangkhoa2016/Python-JSON-API-Server/releases/tag/v1.0.0)
[![GHCR](https://github.com/dangkhoa2016/Python-JSON-API-Server/actions/workflows/publish-docker-images.yml/badge.svg)](https://github.com/dangkhoa2016/Python-JSON-API-Server/actions/workflows/publish-docker-images.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> 🌐 Language / Ngôn ngữ: **English** | [Tiếng Việt](README.vi.md)

A self-hosted, asynchronous REST API for frontend development, rapid prototyping, API integration testing, and backend engineering education. Built with **FastAPI**, async **SQLAlchemy**, SQLite, and optional Redis, it offers persistent CRUD, flexible resource queries, runtime administration, rate limiting, and structured HTTP request logging.

**Intended use:** Resource write endpoints are unauthenticated. Use only synthetic or non-sensitive data; control network access before exposing the API beyond localhost.

[Quick start](#quick-start) · [Docker](#docker) · [Architecture](#architecture) · [API](#api-endpoints) · [Configuration](#configuration) · [HTTP logging](#http-request-logging) · [Testing](#testing) · [Documentation](#documentation)

## Choose an implementation

| Project | Stack | UI | List response |
|---|---|---|---|
| [Node.js](https://github.com/dangkhoa2016/Nodejs-JSON-API-Server) | Node.js / SQLite | None | JSON array |
| [Python](https://github.com/dangkhoa2016/Python-JSON-API-Server) | FastAPI / SQLite | Swagger / ReDoc | JSON array |
| [Dashboard UI](https://github.com/dangkhoa2016/JSON-API-Server-With-Dashboard-UI) | Hono / SQLite | Vue 3 | `{ data, total }` |

## Highlights

- **FastAPI + async SQLAlchemy** — Modern Python async stack with type-safe Pydantic schemas and automatic OpenAPI docs.
- **Multi-tier rate limiting** — Two-tier fallback: Redis (atomic Lua) → in-memory (LRU, 10k entries). Circuit breaker, CIDR-based trusted proxy extraction, and escalating block durations.
- **Docker-ready** — Multi-stage build, **non-root user**, automated DB setup on start, `.env` files excluded. SQLite data persists in a Docker volume.
- **Runtime configuration** — Update rate-limit and Redis settings via admin API and persist them in the database; changes apply immediately in the handling worker. Other workers must reload persisted settings.
- **Administrator authentication** — Admin passwords hashed with argon2, results cached with 5s TTL and 1k-entry LRU. CRUD request bodies limited to 1 MB.
- **Structured HTTP logging** — JSON records on stdout with method, path, status, and processing duration.
- **Cascade deletes** — Deleting a user removes their posts, albums, and todos. Deleting a post removes its comments. Deleting an album removes its photos.
