# fetch_gzh

Public template for fetching and archiving WeChat official account articles.

## What it does
- Accepts a specific `mp.weixin.qq.com` article URL
- Delegates real fetching to a remote browser runtime
- Returns structured JSON
- Produces archive artifacts such as markdown, html, json, and screenshot

## Why this exists
Local fetchers are often blocked by WeChat permission pages, environment checks, or rendering issues. This project standardizes a remote-fetch workflow so downstream tools can consume a stable output contract.

## Public template boundary
This repository is intentionally sanitized.
- No real hostnames
- No real IPs
- No real SSH keys
- No real domains
- No private deployment paths

Use `.env.example` and fill real values only in your private deployment.

## Quick start
```bash
cp .env.example .env
scripts/fetch-gzh 'https://mp.weixin.qq.com/s/xxxxx'
```

## Output contract
See `references/output-contract.md`.

## Architecture
See `references/architecture.md`.
