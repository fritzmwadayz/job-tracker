import subprocess
import sys
import os
from pathlib import Path

# Configuration
APP_DIR = "/opt/job-tracker"
VENV_PYTHON = f"{APP_DIR}/venv/bin/python"
SERVICE_NAME = "job-tracker.service"

def run_command(command, use_sudo=False):
    """Wrapper to run shell commands and catch errors"""
    if use_sudo:
        command = ["sudo"] + command
    
    try:
        print(f"🚀 Running: {' '.join(command)}")
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e.stderr}")
        sys.exit(1)

def deploy():
    # 1. Pre-flight check
    print("--- Starting Deployment ---")

    # 2. Update dependencies
    run_command([VENV_PYTHON, "-m", "pip", "install", "-r", f"{APP_DIR}/requirements.txt"])

    # 3. Reload Systemd (in case the .service file changed)
    run_command(["systemctl", "daemon-reload"], use_sudo=True)

    # 4. Restart the service
    run_command(["systemctl", "restart", SERVICE_NAME], use_sudo=True)

    # 5. Verify status
    status = run_command(["systemctl", "is-active", SERVICE_NAME])
    print(f"✅ Deployment Complete! Service status: {status.strip()}")

if __name__ == "__main__":
    deploy()