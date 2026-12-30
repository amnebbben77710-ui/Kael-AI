# Deploy Kael-AI on Render

The repository includes a Render Blueprint in `render.yaml`.

1. Sign in to Render and connect the GitHub account that owns this repository.
2. In the Render dashboard, choose **New → Blueprint**.
3. Select `amnebbben77710-ui/Kael-AI` and deploy the blueprint.
4. Render generates `ADMIN_SECRET_CODE` automatically. Keep it private.
5. After deployment, add provider keys in the service's **Environment** settings if you have them:
   - `OPENROUTER_API_KEY` enables AI chat.
   - `REPLICATE_API_TOKEN` enables image/video generation.
   Never put these values in source files or send them in chat. The app can start without them, but the corresponding AI features will not work until configured.

The service uses the repository Dockerfile and deploys automatically when the `main` branch changes.

## Free-plan limitations

Render's free web service may sleep after 15 minutes without traffic and can take about a minute to wake. Its local filesystem is temporary, so uploaded knowledge files and local Chroma data are not durable across restarts/redeploys. Free hosting is suitable for testing, not dependable production use.

The old Hugging Face Docker deployment workflow was removed because Hugging Face returned HTTP 402 for free Docker Spaces.
