# Kael-AI

Kael-AI is an Arabic/English multimodal AI starter platform with chat, optional retrieval-augmented generation (RAG), document ingestion, media-provider routing, and a protected owner area.

## Features
- Gradio interface with Arabic/English language selection.
- Hosted chat inference through OpenAI-compatible providers (OpenRouter, Groq, or another compatible endpoint).
- Optional local ChromaDB knowledge base for PDF, EPUB, and TXT files.
- Media generation adapter for configured image/video providers. Provider availability and model permissions depend on the provider account.
- Owner login using a secret stored only in environment variables; no default owner password is committed.
- Bounded Python snippet evaluation in a separate process with timeout and no network guarantee. Treat this as a convenience sandbox, not a hardened security boundary.
- Pytest checks and GitHub Actions CI.

## Quick start
1. Copy `.env.example` to `.env` and set `ADMIN_SECRET_CODE` to a new, strong secret. Never commit `.env`.
2. Set `LLM_API_KEY` and `LLM_BASE_URL` for an OpenAI-compatible chat provider.
3. Install: `pip install -r requirements.txt`
4. Run: `python app.py`
5. Open the local Gradio URL shown in the terminal.

## Environment
See `.env.example`. For deployment, configure secrets in your hosting platform. The previously shared owner code should be considered compromised; replace it with a fresh secret.

## Documents
Upload supported files from the Knowledge tab. Indexing is optional and requires the RAG dependencies. Chroma data is stored in `data/chroma`.

## LoRA
`train_lora.py` provides a minimal supervised fine-tuning entry point. It requires a suitable base model, training dataset, and substantial compute. It does not train a foundation model from scratch.

## Security
- Never expose provider keys or the owner secret in client-side code.
- Use HTTPS in deployment.
- Restrict admin access and rotate secrets.
- The code runner is intentionally disabled unless explicitly enabled and should only be used with trusted inputs. Do not expose it to untrusted users.
- Do not deploy this starter as a public multi-user service without additional authentication, isolation, rate limiting, and abuse controls.

## Project status
Initial scaffold. CI tests can validate core modules, but external model calls and provider-specific media generation require valid credentials and provider-side access.
