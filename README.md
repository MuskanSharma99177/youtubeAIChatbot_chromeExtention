# TubeMind AI — YouTube learning assistant

A Manifest V3 Chrome side-panel extension with Flask, LangChain, FAISS and OpenAI. Ask contextual questions, generate summaries, notes and quizzes, and jump to timestamped excerpts.

## Local beta
1. Use Python 3.11. Run `cd backend`, create a virtual environment, install `pip install -r requirements.txt`.
2. Open chrome://extensions, enable Developer mode, Load unpacked, select the extension directory.
3. Copy .env.example to .env and set ALLOWED_ORIGINS to chrome-extension:// followed by the installed extension ID.
4. Run `python app.py` from backend. Open a YouTube video and click the extension action.
5. Open connection settings and enter your own OpenAI API key. The key stays in panel memory and is transmitted to the configured server. Only use trusted servers. API charges are yours.

## Deployment
Use render.yaml or configure a Render Python web service with backend as root, build command pip install -r requirements.txt, and start command gunicorn --workers 1 --threads 2 --timeout 180 --bind 0.0.0.0:$PORT app:app. Set ALLOWED_ORIGINS to the installed extension origin. Configure Redis for shared rate limiting before scaling. Check /health. In the extension, enter the HTTPS onrender.com endpoint and click Connect. Test captions on the deployed server; cloud IP blocking is a known limitation.

## Compatibility
Supports watch, Shorts, live replay and embed URL parsing; actual content depends on caption availability. Uses available language tracks, including generated captions. For missing/blocked captions, paste an authorized transcript. Authorized audio upload and Whisper transcription are supported (20 MB limit); no automatic media downloads, live capture or visual analysis. Automatic server-side caption retrieval is disabled by default; enable ENABLE_EXPERIMENTAL_CAPTIONS=true only after reviewing applicable terms. Timestamp links are only available for fetched captions, not pasted or transcribed audio. The unofficial caption library is experimental and must be reviewed for applicable YouTube terms before public distribution.

## Beta limitations
BYOK avoids a shared OpenAI billing secret but is not account authentication. The server handles user API keys in memory and should not log requests or credentials. Process-local bounded cache uses a 15-minute lazy expiration and is not durable; Redis rate limits optional. Long transcript processing can time out. Limits: 200k characters of transcript, 2k per question, 10 requests/minute/IP. Summary generation covers the transcript in segments. Model responses may be inaccurate. Dependencies have bounded ranges but are not a reproducible lockfile.

## Before public release
Run CI and manual end-to-end tests, verify caption access and privacy compliance, configure HTTPS, review rate limits and data retention, add icons and screenshots, finalize privacy disclosures, and submit the extension ZIP to Chrome Web Store. Consider account-based authentication and server-side billing before replacing BYOK. See docs/privacy.md.

Legacy root files are retained for reference; use backend/ and extension/ for v2.
