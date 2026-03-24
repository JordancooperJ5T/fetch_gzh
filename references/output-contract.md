# Output Contract

Successful runs should return JSON with fields like:
- `ok: true`
- `url`
- `title`
- `account`
- `blocked`
- `content_too_short`
- `paths.markdown`
- `paths.html`
- `paths.json`
- `paths.screenshot`
- `public_markdown_url`
- `public_html_url`
- `public_json_url`
- `public_screenshot_url`
- `job_id`

Failed runs should still return structured JSON with:
- `ok: false`
- `error`
- optional `detail`
- optional `stage`
- optional `job_id`

Downstream tools should not scrape human-readable logs; they should read this JSON contract.
