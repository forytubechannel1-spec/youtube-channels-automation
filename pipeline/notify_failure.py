"""
Send a failure notification email with pipeline_run.log attached if the
GitHub Actions workflow encounters any error.
"""

from __future__ import annotations

import json
import os
import smtplib
from email.message import EmailMessage
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent
EMAIL_CONFIG_PATH = PIPELINE_DIR / "email_config.json"
LOG_FILE = PIPELINE_DIR.parent / "pipeline_run.log"


def main() -> None:
    if not EMAIL_CONFIG_PATH.exists():
        print("Missing pipeline/email_config.json; cannot send failure alert.", flush=True)
        return

    cfg = json.loads(EMAIL_CONFIG_PATH.read_text(encoding="utf-8"))
    app_password = cfg.get("app_password", "").strip()
    if not app_password:
        print("Missing app_password in email_config.json; cannot send failure alert.", flush=True)
        return

    sender = cfg["sender_email"]
    recipient = cfg["recipient_email"]

    repo = os.environ.get("GITHUB_REPOSITORY", "forytubechannel1-spec/youtube-channels-automation")
    run_id = os.environ.get("GITHUB_RUN_ID", "")
    run_url = f"https://github.com/{repo}/actions/runs/{run_id}" if run_id else f"https://github.com/{repo}/actions"

    log_text = LOG_FILE.read_text(encoding="utf-8", errors="replace") if LOG_FILE.exists() else "No log file captured."
    tail_lines = "\n".join(log_text.splitlines()[-80:])

    workflow_name = os.environ.get("GITHUB_WORKFLOW", "Daily Workflow")
    msg = EmailMessage()
    msg["Subject"] = f"YouTube Automation Hiccup — {workflow_name} Failed (Logs Attached)"
    msg["From"] = sender
    msg["To"] = recipient
    msg.set_content(
        f"Hi Robert,\n\n"
        f"Your automated YouTube workflow encountered an error.\n"
        f"Workflow run: {run_url}\n\n"
        f"--- Last 80 lines of pipeline_run.log ---\n"
        f"{tail_lines}\n"
    )

    if LOG_FILE.exists():
        msg.add_attachment(
            LOG_FILE.read_bytes(),
            maintype="text",
            subtype="plain",
            filename="pipeline_run.log",
        )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, app_password)
        smtp.send_message(msg)
    print(f"Failure notification email sent to {recipient}.", flush=True)


if __name__ == "__main__":
    main()
