# Trendyol Laptop Scraper

A production-style web scraping service that collects laptop listings (name,
price, brand, rating, review count, URL) from an e-commerce marketplace,
cleans and validates the data, stores it in MongoDB, and exposes it through a
FastAPI HTTP API. Built with Scrapy, Beanie (async MongoDB ODM) and FastAPI,
following the Repository pattern and a clean separation between scraping,
data validation, persistence and the API layer.

## Features

- **Scrapy spider** that crawls listing and product pages, de-duplicating by
  URL as it goes.
- **Robust parsing**: product details are extracted primarily from
  `og:*` meta tags and embedded JSON-LD, with a CSS-selector fallback when
  those aren't present.
- **Data validation**: price strings are normalized regardless of locale
  (`"999.99"`, `"999,99 ₺"`, `"1.299,99"` all parse correctly).
- **MongoDB persistence** via the Beanie ODM, with a unique index on URL to
  prevent duplicate entries, wrapped in a Repository pattern (see
  `ARCHITECTURE.md`).
- **FastAPI read API** over the stored data.
- **Dockerized** (Scrapy worker, API, MongoDB) via `docker-compose`.
- **42 automated tests** (unit + integration) that run fully in-memory
  (via `mongomock-motor`), no external services required.

## Project layout

```
src/
  api/          FastAPI app, routes, schemas
  database/     Beanie document model + repository
  models/       Pydantic DTOs
  scrapers/     Scrapy spider, parsers, pipelines, middlewares
  config.py     Environment-based configuration
  exceptions.py Domain exceptions
tests/          Unit + integration tests (pytest)
trendyol_scraper/  Scrapy project settings
```

## Getting started

### 1. Local (Python)

```bash
python -m venv .venv
source .venv/bin/activate        # .venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env              # adjust if needed
```

Run the test suite (no external services needed):

```bash
pytest
```

Run the scraper (requires a running MongoDB, e.g. `docker run -p 27017:27017 mongo:7.0`):

```bash
python run_scraper.py
```

Run the API:

```bash
uvicorn src.api.main:app --reload
```

### 2. Docker

```bash
cp .env.example .env
docker compose up --build
```

This starts MongoDB, the scraper, and the API (`http://localhost:8000`).

## Testing

```bash
pytest -v
```

All 42 tests (parsers, validators, models, and repository/integration tests)
pass against an in-memory MongoDB double, so CI doesn't need a real database.

## Data cleaning

- **Currency normalization**: currency symbols (`₺`, `TL`) are stripped and
  both `.`/`,` decimal conventions are handled before converting to `float`.
- **Whitespace stripping** on extracted text fields (product name, brand).
- **Null ratings** default to `None`/`0` instead of being left missing.
- **Deduplication** via a unique MongoDB index on `url`, enforced at the
  repository layer (raises a `DuplicateItemException` on repeat inserts).

## Notes / limitations

- The spider targets a specific marketplace's page structure; selectors may
  need updating if the site's markup changes.
- `docker-compose.yml` ships with a local-only default DB password
  (`changeme`, overridable via `.env`) purely so `docker compose up` works
  out of the box — change it for anything beyond local development.
- Scraping any website should respect that site's Terms of Service and
  `robots.txt`.
