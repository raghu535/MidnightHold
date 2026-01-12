# Midnight Hold Travel Agent

Autonomous travel agent that monitors travel deals and executes 24-hour holds via UCP.

## Architecture
- **State A: The Watchdog (Monitoring)**: Checks prices every 3 hours.
- **State B: The Midnight Hold (Action)**: Executes hold via UCP.
- **State C: The Safety Valve (Auto-Cancel)**: Cancels expired holds.

## Tech Stack
- **Runtime**: Google Cloud Run
- **Database**: Firebase Firestore
- **Model**: Gemini 3 Pro
- **Integrations**: MCP (Travel Search), UCP (Universal Commerce Protocol)

## Setup
1. Configure Firestore credentials.
2. Install dependencies: `pip install -r requirements.txt`
## Deployment & Automation
1. **Cloud Build**: Run `gcloud builds submit --config cloudbuild.yaml .`
2. **Cloud Scheduler**:
    - **Job 1 (Watchdog)**:
        - Frequency: `0 */3 * * *` (Every 3 hours)
        - Target: `POST` to `https://[SERVICE_URL]/trigger/monitor`
    - **Job 2 (Safety Valve)**:
        - Frequency: `0 * * * *` (Every hour)
        - Target: `POST` to `https://[SERVICE_URL]/trigger/safety`

## User Confirmation
When a hold is executed, the agent triggers a notification. The user must call the following endpoint to confirm:
`POST /agent/confirm-hold/{pnr}`
If not confirmed within 23 hours, the **Safety Valve** will automatically release the hold to avoid penalties.
