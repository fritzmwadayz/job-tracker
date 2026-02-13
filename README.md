# Job Tracker API

A simple internal service for tracking jobs at a small shop/business for example an IT leaning business handling hardware and software issues. The main focus of this project is the backend, deployment and administration.

## Features

- CRUD operations for job tracking
- PostgreSQL database
- FastAPI framework
- Production-ready structure

## Tech Stack

- Python 3.8+
- FastAPI
- SQLAlchemy ORM
- PostgreSQL
- Uvicorn (ASGI server)

## Local Devployment Setup

### 1. Prerequisites

```bash
# Install PostgreSQL (Ubuntu/Debian)
sudo apt update
sudo apt install postgresql postgresql-contrib

# Install PostgreSQL (Fedora)
sudo dnf update
sudo dnf install postgresql postgres-server postgresql-contrib

# Start PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create PostgreSQL user (if needed)
sudo -u postgres psql
# In psql:
# CREATE USER postgres WITH PASSWORD 'postgres';
# ALTER USER postgres WITH SUPERUSER;
```

### 2. The Deployment
#### Create a 'service'/system user
- These have no login shell or home directory.
```bash
sudo useradd -r -s /sbin/nologin jobtracker
```
#### Set up directory permisions
- We'll deploy to a standard location "opt/job-tracker".
```bash
sudo mkdir -p /opt/job-tracker
sudo chown jobtracker:jobtracker /opt/job-tracker
sudo chmod 750 /opt/job-tracker
```
#### Set up systemd service
- We'll manage the app like a real linux service to ensure it starte automatically in the case of reboots.
- Create the service file:
- With a text editor of your choice
```sh
sudo nano /etc/systemd/system/job-tracker.service
```
- Enter the following:
```ini
[Unit]
Description = Gunicorn instance to serve Job Tracker API
After = network.target postgresql.service

[Service]
User = jobtracker
Group = jobtracker
WorkingDirectory = /opt/job-tracker
ExecStart = /opt/job-tracker/venv/bin/gunicorn -w 4 -k uvicorn.workers UvicornWorker app.main:app --bind 127.0.0.0:8000

[Install]
WantedBy = multi-user.target
```
- PostgreSQL
Ensure postgres pg_hba.conf allows the system user jobtracker to connect.
Use a .env file, set permissions to 600 so only jobtracker user can it.

#### Finish deployment
- Create a virtual environment sand box. Avoid using system python on the server.
- As admin.
```sh
sudo -u jobtracker python -m venv /opt/job-tracker/venv
sudo -u jobtracker /opt/job-tracker/venv/bin/pip install -r /opt/job-tracker/requirements.txt
```
- Environment variable management
- Create /opt/job-tracker.env
```
DATABASE_URL=""
LOG_LEVEL=info
```
- Restrict ownership to service
```sh
sudo chown jobtracker:jobtracker /opt/job-tracker/.env 
sudo chmod 600 /opt/job-tracker/.env
```
- Or as jotracker user.
```sh
sudo su -s /bin/bash job-tracker

#Then run
chmod 600 /opt/job-tracker/.env 
```
- Firewall (firewalld)
Fedora has firewalld enabled by default. Even if the app is running it won't be reachable from another machine (or your browser if using the LAN IP) until you open the port.
```sh
#Open port 8000 temporarily to test
sudo firewallcmd -- add-port = 8000/tcp 

#Once you know it works, make it permanent
sudo firewall-cmd --runtime-to-permanent
```

#### Testing the service
- Once the service has been created, run the folowing "Big 3" commands.
```sh
sudo systemctl daemonreload #Tell systemd you added/changed a service file

sudo systemctl enable job-tracker.service

sudo systemctl start job-tracker

sudo systemctl status job-tracker
```