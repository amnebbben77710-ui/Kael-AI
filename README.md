---
title: Kael-AI
emoji: 🤖
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
---

# Kael-AI

Kael-AI is an Arabic/English multimodal AI application with hosted chat, retrieval-augmented generation (RAG), document ingestion, image/video generation, and an optional LoRA training workflow.

## Features
- Arabic/English Gradio chat using an OpenAI-compatible inference endpoint.
- Optional ChromaDB knowledge base for PDF, EPUB, and TXT documents.
- Dedicated image and video studios backed by the official Replicate HTTP API.
- Model-specific advanced JSON inputs so users can control supported resolution, aspect ratio, quality, duration, frame rate, camera and other parameters exposed by their chosen model.
- Prediction status checking and returned output URLs.
- Owner secret read only from server environment variables.
- Pytest checks and GitHub Actions CI.

## Quick start
1. Copy `.env.example` to `.env` and fill in the server-side values.
2. Set `LLM_API_KEY`, `LLM_BASE_URL`, and `LLM_MODEL` for an OpenAI-compatible chat provider.
3. Install: `pip install -r requirements.txt`
4. Run: `python app.py`
5. Open the local Gradio URL shown in the terminal.

## Image and video generation
Configure `REPLICATE_API_TOKEN`, `IMAGE_MODEL`, and `VIDEO_MODEL`. Model values must be in `owner/name` format. The UI submits the prompt plus the advanced JSON object to the selected model. **Input fields are model-specific**: use the schema shown on that model's Replicate page. For example, one model may support `width` and `height`, while another may use `aspect_ratio`, `resolution`, `duration`, or image input fields. The app deliberately does not claim every model supports 4K; it exposes the maximum quality only where the selected model/API supports it. Generation is billed by the provider and requires account access/credits. Long-running jobs return a prediction ID and can be checked in the Video Studio status section.

## Documents
Upload supported files from the Knowledge tab. Indexing is optional and requires the RAG dependencies. Chroma data is stored in `data/chroma`.

## LoRA training
`train_lora.py` is an optional supervised fine-tuning entry point, not a trained model. It requires a compatible base model, a prepared JSONL dataset with a `text` field, and suitable GPU resources. Install optional packages using `pip install -r requirements-training.txt`. A successful run creates adapter weights under the selected output directory; no training is performed by ordinary app startup or CI.

## Security and deployment
- Never expose provider API keys or the owner secret in client-side code or Git.
- Use HTTPS, real per-user authentication, rate limits, storage controls, and abuse protections before public multi-user deployment.
- The owner UI's in-memory state is a convenience gate, not a complete production authentication system.
- `sandbox.py` is not a hardened security boundary. Keep code execution disabled on public deployments.
- Do not deploy this starter publicly until authentication/session isolation has been strengthened.

## Build and verification
Pushes to `main` trigger GitHub Actions tests. CI validates code-level behavior; it does not prove that external provider credentials work, train a model, or generate paid media.
