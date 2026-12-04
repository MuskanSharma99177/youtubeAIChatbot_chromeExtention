# Draft privacy disclosure — review before publishing

TubeMind AI processes the active YouTube video ID, user questions, selected transcript text and recent conversation context to generate answers. Requests are sent to the configured backend and relevant text is sent to OpenAI for embeddings and generation. The beta requires users to provide their own OpenAI API key, transmitted to the configured backend for processing; it is not intentionally stored by the app. Use only a trusted HTTPS backend in production.

Chat history is stored locally in Chrome extension storage per video and can be cleared using Clear chat. The backend maintains a bounded in-memory index cache until eviction or restart. Hosting providers and OpenAI may have separate logging and retention practices; verify these before publishing. No intentional sale of user data or advertising tracking is implemented.

Only submit material you are authorized to process. Before publication, add the actual operator contact, hosting provider, retention terms, deletion process and applicable privacy rights. This is a draft, not a completed legal policy.

Authorized audio upload is optional; selected files are sent to the backend and OpenAI for transcription after explicit confirmation. The app does not intentionally persist audio files. Hosting and provider retention still require verification. Cached indexes expire lazily after 15 minutes or on eviction/restart.
