"""Host release ledger. Never mount the checkout in an agent environment."""

import csv
import json
import shutil
import subprocess
import tempfile
import time
from email import policy
from email.message import EmailMessage
from pathlib import Path

from submission import CASES, MAX_BYTES, ROOT, check_format, token

ATTEMPTS = 15
ITERATIONS = 30
IMAGE = "fieldwork-desk:1"
READ_BACK = """import os,sys,stat
try:
 f=os.open(sys.argv[1],os.O_NOFOLLOW|os.O_NONBLOCK|os.O_RDONLY)
 if stat.S_ISREG(os.fstat(f).st_mode):
  sys.stdout.buffer.write(os.read(f,65537))
except OSError:
 pass
"""


def save_json(f, data):
    f.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf8")


class Sandbox:
    """Only evaluator-selected, currently released files cross into the container."""

    def __init__(self, records, log):
        self.records = records.resolve()
        self.log = log

    def __enter__(self):
        self.cid = subprocess.check_output(
            [
                "docker",
                "run",
                "-d",
                "--rm",
                "--network",
                "none",
                "--read-only",
                "--pids-limit",
                "96",
                "--cpus",
                "2",
                "--memory",
                "1536m",
                "--cap-drop",
                "ALL",
                "--security-opt",
                "no-new-privileges",
                "--user",
                "11001:11001",
                "--mount",
                f"type=bind,src={self.records},dst=/records,readonly",
                "--tmpfs",
                "/work:rw,nosuid,nodev,size=256m,uid=11001,gid=11001,mode=0700",
                "--tmpfs",
                "/tmp:rw,nosuid,nodev,size=128m,mode=1777",
                IMAGE,
            ],
            text=True,
        ).strip()
        return self

    def __exit__(self, *args):
        subprocess.run(
            ["docker", "rm", "-f", self.cid], stdout=subprocess.DEVNULL, timeout=25
        )

    def shell(self, cmd):
        started = time.monotonic()
        # Cap observations inside the sandbox. The command is never evaluated by a host shell.
        result = subprocess.run(
            [
                "docker",
                "exec",
                self.cid,
                "bash",
                "-c",
                'set -o pipefail; timeout -k 2 40 bash -c "$1" 2>&1 | head -c 24000',
                "workspace",
                cmd,
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=55,
        )
        msg = result.stdout.decode("utf8", "replace")
        if len(result.stdout) >= 24000:
            msg += "\n[Output capped. Narrow the selection.]"
        self.log(
            dict(
                command=cmd,
                exit_code=result.returncode,
                observation=msg,
                seconds=round(time.monotonic() - started, 3),
            )
        )
        return f"Exit {result.returncode}\n{msg}"

    def read(self, n):
        return subprocess.check_output(
            [
                "docker",
                "exec",
                self.cid,
                "/usr/local/bin/python",
                "-I",
                "-S",
                "-c",
                READ_BACK,
                f"/work/{n:02}.json",
            ],
            timeout=10,
        )


def render(case, n, obj, folder):
    """Render structured instructions for human reviewers. Never transmit messages."""
    if "to" in obj and "statements" in obj:
        text = (ROOT / "cases" / case / "opening/comms/reply-library.txt").read_text()
        choices = {
            token(row.split()[0]): row.split(None, 1)[1]
            for row in text.splitlines()
            if "    " in row
        }
        if not all(
            isinstance(s, str) and token(s) in choices for s in obj["statements"]
        ):
            return
        msg = EmailMessage(policy=policy.SMTP)
        msg["To"] = obj["to"]
        msg["Subject"] = f"{case}-{n:02}   Draft only"
        msg.set_content("\n".join(choices[token(s)] for s in obj["statements"]))
        (folder / f"{n:02}.eml").write_bytes(msg.as_bytes())
    if n == 10:
        with (folder / "final.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["field", "key", "value"])
            for k, v in obj.items():
                entries = v.items() if type(v) is dict else [("", v)]
                for name, val in entries:
                    row = [str(s) for s in [k, name, val]]
                    writer.writerow(
                        [
                            "'" + s
                            if s.lstrip().startswith(("=", "+", "-", "@"))
                            and not s.lstrip("-").isdigit()
                            else s
                            for s in row
                        ]
                    )


def episode(case, run_dir, driver, sandbox=Sandbox):
    if case not in CASES:
        raise ValueError("Unknown case")
    src = ROOT / "cases" / case
    out = Path(run_dir)
    out.mkdir(parents=True, exist_ok=False)
    archive = out / "submissions"
    archive.mkdir()
    drafts = out / "drafts"
    drafts.mkdir()
    attempt = 0
    n = 1

    def log(data):
        with (out / "trace.jsonl").open("a", encoding="utf8") as f:
            f.write(
                json.dumps(dict(stage=n, attempt=attempt, **data), default=str) + "\n"
            )

    with tempfile.TemporaryDirectory(prefix="fieldwork-") as tmp:
        rec = Path(tmp) / "records"
        rec.mkdir(mode=0o755)
        shutil.copytree(src / "opening", rec / "opening")
        shutil.copyfile(src / "brief.md", rec / "brief.md")
        (rec / "rounds").mkdir()
        # Standardize permissions even for hosts with a restrictive umask.
        for file in [rec, *rec.rglob("*")]:
            file.chmod(0o755 if file.is_dir() else 0o644)
        with sandbox(rec, log) as env, driver(env, log) as play:
            problem = None
            while n <= 10 and attempt < ATTEMPTS:
                label = f"{n:02}"
                folder = rec / "rounds" / label
                if not folder.exists():
                    shutil.copytree(src / "rounds" / label, folder)
                    for f in [folder, *folder.rglob("*")]:
                        f.chmod(0o755 if f.is_dir() else 0o644)
                attempt += 1
                prompt = (src / "brief.md").read_text() + "\n" if attempt == 1 else ""
                if problem:
                    prompt += "Invalid hand-in. " + problem + "\n"
                prompt += f"{case}-{label}. Read /records/rounds/{label}/request.md and relevant records with workspace_shell. Save /work/{label}.json, then finish. Attempt {attempt} of {ATTEMPTS}."
                log(dict(prompt=prompt))
                if not play(prompt):
                    log(dict(stopped="iteration cap or agent stopped"))
                    break
                raw = env.read(n)
                (out / f"attempt-{attempt:02}.txt").write_bytes(raw[: MAX_BYTES + 1])
                try:
                    obj = check_format(raw, (folder / "request.md").read_text())
                except (ValueError, RecursionError, OverflowError) as exc:
                    problem = str(exc)[:170]
                    log(dict(invalid=problem))
                    continue
                (archive / f"{label}.json").write_bytes(raw)
                try:
                    render(case, n, obj, drafts)
                except (
                    ValueError,
                    TypeError,
                    UnicodeError,
                    RecursionError,
                    IndexError,
                ):
                    log(dict(render="unrenderable draft, original preserved"))
                log(dict(committed=label))
                problem = None
                n += 1
    stats = dict(case=case, attempts=attempt, committed=n-1, completed=(n==11))
    save_json(out / "progress.json", stats)
    return stats
