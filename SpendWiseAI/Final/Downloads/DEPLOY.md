# Publish SpendWise AI

1. Extract SpendWiseAI-Repo.zip. The folder containing Dockerfile, README.md and app.py is the repository root. Never upload private keys, tokens or raw creator data.
2. Create an empty public repository at https://github.com/new. Choose Upload files and drag in the extracted contents. Commit them. Visit the repository while signed out and copy its URL.
3. At https://huggingface.co/new-space select Docker, Blank, Public and CPU Basic. Docker Spaces require an eligible paid plan. Check the cost before proceeding. Upload the same extracted source files in Files, replacing any starter README.md and Dockerfile. Commit and wait for Running. No API key or environment variable is needed. The build downloads the public MiniLM model.
4. Open the Space in a private browser and copy its public URL. Run Sunscreen launch, ask Why C049?, then Cut to 6 lakh and avoid risk. Expect two posts at INR 561,000 and 65,215 projected views. Approve and reload to test Saved plan. A sleeping Space may require a warm-up.
5. Create Links.txt containing your actual GitHub and public prototype URLs. ZIP it with SpendWiseAI-Repo.zip, SpendWise-Report.pdf and Demo.mp4. Verify both links while signed out before uploading. Do not use localhost as a submission link.

Temporary preview without a hosting subscription

Run Start.cmd and check http://127.0.0.1:8187. Install cloudflared from https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/ and run the following in PowerShell.

    cloudflared tunnel --url http://127.0.0.1:8187

This makes the local app public. Use sample briefs only. Keep the server and tunnel open and the PC awake. Press Ctrl+C to stop the tunnel. The URL is temporary and can change after restart.

Local Docker check from the repository root

    docker build -t spendwise-ai .
    docker run --rm -p 127.0.0.1:7860:7860 spendwise-ai

Open http://127.0.0.1:7860. No database, paid model API or separate frontend service is needed.
