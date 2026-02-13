# Job Tracker Service Postmortem – Fedora Deployment

Date: 2026-02-13
Author: Mwadime Mwaiseghe
Service: Job Tracker (Gunicorn + FastAPI)
Environment: Fedora 40, systemd, SELinux Enforcing

## 1. Incident Summary

**Symptom**: Service failed to start (status=203/EXEC) after system reboot.

**Duration**: ~2 hours.

**Impact**: Job Tracker API unavailable; users could not access data.

**Immediate Cause**: SELinux prevented execution of /opt/job-tracker/venv/bin/gunicorn. Unix permissions were correct.

## 2. Timeline
Time	Event
~16:00	System reboot (power cycles)
16:43	job-tracker.service failed with 203/EXEC
18:05	Checked filesystem permissions; venv/bin/gunicorn blocked by SELinux
18:25	Applied chcon -R -t bin_t /opt/job-tracker/venv/bin
18:26	Service started successfully; logs indicate app running
18:30	Application-level DB permission error surfaced
18:35	Fixed PostgreSQL privileges for jobtracker_user

## 3. Root Causes

**SELinux policy enforcement**: Fedora labels /opt/job-tracker/venv/bin/gunicorn incorrectly (httpd_sys_content_t) by default.

**Database role privileges**: jobtracker_user lacked SELECT/INSERT/UPDATE privileges on jobs table.

**Power cycle exposure**: systemd evaluates binary path and SELinux labels at startup; prior manual testing bypassed this.

## 4. Immediate Fixes Applied

**Corrected SELinux file type**:
```sh
sudo chcon -R -t bin_t /opt/job-tracker/venv/bin
```

**Adjusted PostgreSQL privileges**:
```sql
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE jobs TO jobtracker_user;
```

Verified service startup and database access.

## 5. Long-Term Mitigation / Deployment Updates

### OS & SELinux:
Add SELinux policy consideration in deployment guide.
Ensure /opt/job-tracker/venv/bin has correct type (bin_t) after initial setup.
Optionally, consider placing service under /srv/job-tracker for less SELinux friction.
Directory traversal permissions (x) must exist for /opt/job-tracker and children.

### Database:
Document required DB user privileges for app tables and sequences.
Include default grants for new tables created by migrations.

### Systemd:
Ensure User=jobtracker is correct.
Verify executable paths are accessible and labeled before enabling service.

### 6. Lessons Learned

Systemd, SELinux, and database permissions are independent layers; failure in any can break the stack.
Manual testing may hide real startup issues.
Permissions and labels must be declaratively defined in deployment instructions.