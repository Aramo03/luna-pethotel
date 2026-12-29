# Luna Pet Hotel

Django API + React frontend for the Luna Pet Hotel website.

## Run locally

```powershell
cd backend
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_luna
python manage.py runserver 8000
```

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173

Admin: http://127.0.0.1:8000/admin
API: http://127.0.0.1:8000/api/rooms/

The admin panel uses Django Unfold with Luna branding.

## AI customer assistant

Set `OPENAI_API_KEY` in the local environment or production `.env` file. The key stays on the Django server. The customer assistant is restricted to `OPENAI_MODEL=gpt-6-luna` and the official OpenAI API; a different model setting is rejected instead of silently falling back. Without a configured key, the chat API returns a setup error instead of a fabricated answer.

Manage confirmed assistant facts in Django Admin under **AI knowledge base**. Active entries are combined at request time with the current rooms, extra service prices, and FAQs. Add confirmed opening hours, policies, or pet requirements there as needed.

The public endpoint is `POST /api/assistant/chat/` and is limited to 12 requests per minute per client IP by default. Conversation history is sent with the active browser conversation and is not stored server-side.

## Production

The live site is served from Docker on the VPS:

- Domain: https://lunalove.pet
- Server: `161.97.151.121`
- App path: `/opt/luna`

GitHub Actions runs tests on every push and pull request. A successful push to `main` uploads the project and runs `scripts/deploy.sh`.

Before each deploy, CI checks the production Django settings and rehearses a full deploy and rollback. On the server, `scripts/deploy.sh` builds the new release and checks its settings and migrations while the current site keeps running. If the new release fails its health checks, the previous release is restored automatically. The database is restored too when the failed release applied migrations. The last 10 database backups are kept in `/app/data/backups` inside the backend container.

Create an admin user on the server:

```bash
cd /opt/luna
docker compose exec backend python manage.py createsuperuser
```

Required repository secrets:

| Secret | Value |
|---|---|
| `SSH_HOST` | `161.97.151.121` |
| `SSH_USER` | server SSH user, usually `root` |
| `SSH_KEY` | private deploy key |
| `DEPLOY_PATH` | `/opt/luna` |

On the server, keep `.env` out of Git. Copy `.env.example` to `/opt/luna/.env` and set a real secret key and admin password.

DNS for `lunalove.pet` and `www.lunalove.pet` must use A records that point to `161.97.151.121`. After DNS is updated, issue HTTPS with:

```bash
bash /opt/luna/scripts/issue-cert.sh
```
