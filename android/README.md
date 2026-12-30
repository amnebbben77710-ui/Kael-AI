# Kael AI Android app

This is an Android client for the Kael-AI Python/Gradio server. The Python backend cannot run as a normal Android APK, so the APK securely connects to a deployed HTTPS server. On first launch, enter the public HTTPS URL of the deployed Gradio app. The URL can be changed later from the app's back/settings screen.

## Build
Open this directory in Android Studio (JDK 17, Android SDK 35) or run:
`gradle :app:assembleDebug`

The GitHub Actions workflow builds a debug APK and uploads it as an artifact. For Play Store distribution, configure signing secrets and create a signed release build.

## Backend prerequisite
Deploy the repository's Python app to a Python/Gradio-compatible host and configure server-side environment variables described in the root README. Do not put API keys or owner secrets in the APK.
