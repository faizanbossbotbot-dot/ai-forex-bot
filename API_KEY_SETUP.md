# Private API key setup

The M1 signal is calculated from MT5 broker candles and does **not** need an AI API key.

If you later enable AI research, keep the key on the server:

1. In the project folder, copy `.env.example` and name the copy `.env`.
2. Open `.env` in Notepad and set `AI_API_KEY=your_private_key`.
3. Keep `.env` out of GitHub and ZIP files. `.gitignore` already excludes it.
4. For a hosted deployment, add `AI_API_KEY` in the hosting provider's server-side Environment Variables / Secrets settings. Do not put it in HTML, JavaScript, a public dashboard field, or a GitHub repository.

Never send the key in chat or share it with visitors. The dashboard intentionally has no API-key settings form and no API route that returns the key.
