---
name: fetch-gzh
description: Fetch and archive WeChat official account articles (mp.weixin.qq.com) through a remote browser runtime, returning markdown/html/json/screenshot outputs. Use when you need to capture a specific WeChat article URL into reusable files, especially when local fetchers are blocked by permission pages, captcha, or rendering issues.
---

# fetch-gzh

Use this skill to fetch a specific WeChat article URL and archive it into structured files.

## Core rule
For `mp.weixin.qq.com` URLs, do not rely on local readability fetch, local Scrapling, or ad-hoc browser sessions. Use the provided remote fetch entrypoint.

## Public template boundary
This public skill must stay deployment-agnostic.
- Do not hardcode real hostnames, IPs, keys, domains, or absolute private paths.
- Read deployment details from environment variables.
- Keep output contract stable so other skills/tools can call it.

## Standard call
Prefer:

```bash
scripts/fetch-gzh 'https://mp.weixin.qq.com/s/xxxxx'
```

Equivalent:

```bash
python3 scripts/fetch_gzh_remote.py 'https://mp.weixin.qq.com/s/xxxxx'
```

## Expected output
Return JSON containing at least:
- `ok`
- `title`
- `account`
- `public_markdown_url`
- `public_html_url`
- `public_json_url`
- `public_screenshot_url`
- `paths`

## Files to read when editing
- `references/architecture.md`
- `references/output-contract.md`

## Notes
- Prefer remote job submission + polling over one long-lived SSH session.
- Treat permission pages, captcha pages, and too-short content as structured failures.
- Preserve UTF-8 HTML output.
