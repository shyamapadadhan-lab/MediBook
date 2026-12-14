# MediBook

A Django and SQLite appointment booking demo. Use fictional details. Anyone with the booking phone number can view and cancel visits.

## Project team

Shyamapada Dhan, Suresh Koley and Soumik Ghosh.

## Run locally

For a fresh copy with an empty database, run these commands in PowerShell.

```powershell
python -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
.\venv\Scripts\python manage.py migrate
.\venv\Scripts\python manage.py loaddata doctors
.\venv\Scripts\python manage.py createsuperuser
.\venv\Scripts\python manage.py runserver 127.0.0.1:8765
```

Open http://127.0.0.1:8765/ in your browser. For later runs, double-click `Start MediBook.cmd`. Press Ctrl+C to stop.

Use `/admin/` to edit doctors and confirm visits. Run `.\venv\Scripts\python manage.py test` to check bookings.

Doctor portraits from the [Clinic template](https://bootstrapmade.com/clinic-bootstrap-template/) by BootstrapMade, distributed by ThemeWagon. The interface uses Bootstrap 5 and Bootstrap Icons.
