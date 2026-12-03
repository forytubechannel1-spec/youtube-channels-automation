# Cloud Automation Setup (GitHub Actions)

This lets your daily 1:05 PM YouTube upload + email notification run in the cloud even when your laptop is off.

## Step 1: Create a Private GitHub Repository
1. Go to [github.com/new](https://github.com/new) and create a **Private** repository (e.g., `youtube-channels-automation`).
2. Push this folder to GitHub (`.gitignore` automatically keeps your secrets out of git):
   ```powershell
   cd "C:\Users\Robert Albert\.gemini\antigravity\scratch\youtube-channels"
   git init
   git add .
   git commit -m "Initial YouTube automation pipeline and Shorts backlog"
   git branch -M main
   git remote add origin https://github.com/<YOUR_USERNAME>/youtube-channels-automation.git
   git push -u origin main
   ```

## Step 2: Add 4 Repository Secrets
In your GitHub repo, go to **Settings → Secrets and variables → Actions → New repository secret** and add these 4 secrets (copy-paste the full JSON contents of each local file):

1. `YT_CLIENT_SECRET_JSON` → contents of `pipeline/client_secret.json`
2. `YT_TOKEN_HISTORY_JSON` → contents of `pipeline/tokens/history-facts.json`
3. `YT_TOKEN_AI_JSON` → contents of `pipeline/tokens/ai-news.json`
4. `YT_EMAIL_CONFIG_JSON` → contents of `pipeline/email_config.json`

## Step 3: Test It Once
Go to **Actions → Daily YouTube Shorts Upload → Run workflow** to trigger a manual test run (note: only do this after 1:00 PM when your daily quota resets, or it will hit today's quota). After that, it runs automatically every day at **1:05 PM**!
