#!/usr/bin/env python3
import json
import os
import shlex
import subprocess
import sys
import time
import uuid
from pathlib import Path
from urllib.parse import urlparse


def load_dotenv(path: Path):
    if not path.exists():
        return
    for line in path.read_text(encoding='utf-8').splitlines():
        s = line.strip()
        if not s or s.startswith('#') or '=' not in s:
            continue
        k, v = s.split('=', 1)
        os.environ.setdefault(k.strip(), v.strip())


def getenv(name: str, default: str | None = None, required: bool = False):
    value = os.environ.get(name, default)
    if required and not value:
        raise SystemExit(json.dumps({"ok": False, "error": f"missing env: {name}"}, ensure_ascii=False))
    return value


def run_ssh(host: str, port: str, key: str, remote_cmd: str):
    cmd = [
        'ssh', '-i', key,
        '-o', 'StrictHostKeyChecking=no',
        '-o', 'ServerAliveInterval=15',
        '-o', 'ServerAliveCountMax=4',
        '-o', 'ConnectTimeout=20',
        '-p', port,
        host,
        remote_cmd,
    ]
    return subprocess.run(cmd, capture_output=True, text=True)


def fail(msg, code=1, **extra):
    data = {"ok": False, "error": msg}
    data.update(extra)
    print(json.dumps(data, ensure_ascii=False))
    sys.exit(code)


def main():
    root = Path(__file__).resolve().parents[1]
    load_dotenv(root / '.env')

    if len(sys.argv) < 2:
        fail('Usage: scripts/fetch-gzh <url>')

    url = sys.argv[1].strip()
    if urlparse(url).netloc.lower() != 'mp.weixin.qq.com':
        fail('unsupported host', 2, expected='mp.weixin.qq.com')

    ssh_user = getenv('FETCH_GZH_SSH_USER', required=True)
    ssh_host = getenv('FETCH_GZH_SSH_HOST', required=True)
    ssh_port = getenv('FETCH_GZH_SSH_PORT', '22')
    ssh_key = os.path.expanduser(getenv('FETCH_GZH_SSH_KEY', required=True))
    remote_script = getenv('FETCH_GZH_REMOTE_SCRIPT', required=True)
    remote_jobs_dir = getenv('FETCH_GZH_REMOTE_JOBS_DIR', required=True)
    max_wait = int(getenv('FETCH_GZH_TIMEOUT_SECONDS', '300'))

    host = f'{ssh_user}@{ssh_host}'
    job_id = f'fg_{uuid.uuid4().hex[:12]}'
    job_dir = f'{remote_jobs_dir}/{job_id}'
    q_jobs = shlex.quote(remote_jobs_dir)
    q_job = shlex.quote(job_dir)
    q_url = shlex.quote(url)
    q_script = shlex.quote(remote_script)

    submit_cmd = (
        f"mkdir -p {q_jobs} {q_job} && "
        f"nohup sh -c {shlex.quote(f'python3 {q_script} {q_url} > {q_job}/result.json 2> {q_job}/stderr.log; printf %s $? > {q_job}/exit.code')} >/dev/null 2>&1 & "
        f"printf %s {shlex.quote(job_id)}"
    )
    proc = run_ssh(host, ssh_port, ssh_key, submit_cmd)
    if proc.returncode != 0:
        fail(proc.stderr.strip() or proc.stdout.strip() or f'ssh exit {proc.returncode}', proc.returncode, stage='submit')

    deadline = time.time() + max_wait
    while time.time() < deadline:
        poll_cmd = (
            f"if [ -f {q_job}/exit.code ]; then "
            f"printf '__STATUS__ done\\n'; cat {q_job}/exit.code; "
            f"printf '\\n__RESULT__\\n'; cat {q_job}/result.json 2>/dev/null || true; "
            f"printf '\\n__STDERR__\\n'; cat {q_job}/stderr.log 2>/dev/null || true; "
            f"else printf '__STATUS__ running\\n'; fi"
        )
        proc = run_ssh(host, ssh_port, ssh_key, poll_cmd)
        if proc.returncode == 0:
            out = proc.stdout or ''
            if out.startswith('__STATUS__ running'):
                time.sleep(3)
                continue
            if out.startswith('__STATUS__ done'):
                try:
                    _, rest = out.split('\n', 1)
                    exit_code_str, rest = rest.split('\n__RESULT__\n', 1)
                    result_raw, stderr_raw = rest.split('\n__STDERR__\n', 1)
                    exit_code = int(exit_code_str.strip() or '1')
                except Exception:
                    fail('invalid remote poll payload', 3, stage='poll', raw=out, job_id=job_id)
                if exit_code != 0:
                    try:
                        data = json.loads((result_raw or '').strip()) if (result_raw or '').strip() else {"ok": False, "error": (stderr_raw or '').strip() or f'remote exit {exit_code}'}
                    except Exception:
                        data = {"ok": False, "error": (stderr_raw or '').strip() or f'remote exit {exit_code}', "raw": (result_raw or '').strip()}
                    data.setdefault('job_id', job_id)
                    print(json.dumps(data, ensure_ascii=False))
                    sys.exit(exit_code)
                try:
                    data = json.loads((result_raw or '').strip())
                except Exception:
                    fail('invalid remote json', 4, stage='poll', raw=(result_raw or '').strip(), stderr=(stderr_raw or '').strip(), job_id=job_id)
                data.setdefault('job_id', job_id)
                print(json.dumps(data, ensure_ascii=False))
                return
        time.sleep(3)

    fail('remote job timeout', 5, stage='poll', job_id=job_id)


if __name__ == '__main__':
    main()
