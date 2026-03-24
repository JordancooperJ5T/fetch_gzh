# Architecture

## Flow
1. Local entrypoint validates the target URL.
2. Local entrypoint submits a remote fetch job over SSH.
3. Remote runtime executes a browser-based WeChat fetcher.
4. Remote runtime writes result artifacts and a JSON result file.
5. Local entrypoint polls until completion and prints the final JSON.

## Why remote runtime
WeChat pages often block local fetch attempts with permission pages, captcha, or environment checks. A centralized remote browser runtime makes behavior more consistent.

## Public vs private boundary
Public repo contains:
- entrypoint scripts
- env template
- output contract
- skill instructions

Private deployment contains:
- real SSH target
- real remote script path
- real storage/public URL mapping
- monitoring schedules and notification wiring
