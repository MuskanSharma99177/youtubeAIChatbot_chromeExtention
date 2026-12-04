# Public beta release gates
- Confirm all GitHub Actions checks on the latest commit.
- Test unpacked extension on Chrome 116+; watch, Shorts, switching videos, reload, history clear.
- Test authorized pasted transcript, authorized audio upload, selected caption languages, missing captions, invalid API key, rate limits and long transcripts.
- Deploy backend on Render using Python 3.11; configure exact extension origin and Redis for shared limits.
- Test HTTPS /health and authenticated chat from the extension; confirm API keys are never logged.
- Review YouTube terms before enabling experimental caption retrieval; keep off otherwise.
- Review BYOK model, provider terms, privacy disclosure, deletion process and developer contact before distribution.
- Add store icons/screenshots, final production host permission, and package only extension/ for submission.
- Account authentication, centrally billed quotas, video-frame analysis and live processing are future work.
