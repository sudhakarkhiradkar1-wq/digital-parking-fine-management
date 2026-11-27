# Digital Parking Fine Management System

A Flask + SQLite web application for an academic mini project.

## Run locally
1. Install Python 3.10+.
2. Open a terminal in this folder.
3. Run `pip install -r requirements.txt`
4. Run `python app.py`
5. Open http://127.0.0.1:5000

## Deploy publicly
This project can be deployed to a Python hosting provider such as Render:
1. Upload this folder to a GitHub repository.
2. Create a new Web Service in Render and connect that repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Choose a persistent disk and mount it at the directory containing `parking_system.db` if you need SQLite data to survive redeploys/restarts. Configure DB_PATH to that persistent location for production.
6. After deployment, share the HTTPS URL provided by the host.

## Important
- Fine values are sample academic-project values, not official government penalty rates.
- This demo has no authentication. Do not enter real personal information or expose it as a public production system without adding admin authentication, access controls, backups and security hardening.
- The Flask secret key should be set through an environment variable before public deployment.
