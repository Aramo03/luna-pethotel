# Luna Pet Hotel

Django API + React frontend for the Luna Pet Hotel website.

## Run locally

```powershell
cd backend
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_luna
python manage.py runserver 8001
```

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173

Admin: http://127.0.0.1:8001/admin
API: http://127.0.0.1:8001/api/rooms/

The admin panel uses Django Unfold with Luna branding.

## Production

The live site is served from Docker on the VPS:

- Domain: https://lunalove.pet
- Server: `161.97.151.121`
- App path: `/opt/luna`

GitHub Actions runs tests on every push and pull request. A successful push to `main` uploads the project and runs `scripts/deploy.sh`.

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
