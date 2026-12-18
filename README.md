# BrightSmile Dental Clinic Website (Flask)

## Run locally
```
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac / Linux
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Admin panel
Open /admin/login to see the appointment requests.

Set your own secrets before going live:
```
set SECRET_KEY=your-long-random-string       # Windows
set ADMIN_PASSWORD=your-strong-password
export SECRET_KEY=...                         # Mac / Linux
export ADMIN_PASSWORD=...
```
Default admin password (for local testing only): admin123

## Customize
Clinic name, services, doctors and reviews are at the top of app.py.
