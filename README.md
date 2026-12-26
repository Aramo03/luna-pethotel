# Luna Pet Hotel

Django API + simple React frontend for the Luna Pet Hotel website.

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
