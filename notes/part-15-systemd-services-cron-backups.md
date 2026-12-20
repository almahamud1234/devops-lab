# Part 15: Linux Systemd Services & Automated Backups (Cron)

## Key Concepts
- **Systemd Unit Files (`/etc/systemd/system/*.service`):** Manages background daemons with `[Unit]` dependencies, `[Service]` execution/restart policies (`Restart=always`), and `[Install]` boot targets (`multi-user.target`).
- **Service Management & Logs:** `systemctl daemon-reload`, `enable --now`, `status`, and `journalctl -u <service>` for inspecting logs.
- **Automated Backups & Cron:** Scheduled tasks via `crontab` (`minute hour day month weekday`) paired with timestamped `tar` archives and retention cleanup (`find ... -mtime +7 -delete`).

## Commands Practiced
- `sudo systemctl daemon-reload && sudo systemctl enable --now demo-worker.service`
- `sudo systemctl status demo-worker.service --no-pager`
- `sudo journalctl -u demo-worker.service -n 3 --no-pager`
- `tar -czf backup_<timestamp>.tar.gz ...`

## Interview Q&A
1. **How do you run a custom script or binary as a persistent Linux service that survives reboots?**
   - Create a `.service` unit file under `/etc/systemd/system/` with `ExecStart` and `Restart=always`, run `systemctl daemon-reload`, and enable/start it with `systemctl enable --now <service>`.
2. **How do you inspect logs for a specific systemd service?**
   - Use `journalctl -u <service-name>` (with `-f` for live tailing or `-n` for recent lines).
3. **What does the cron expression `0 2 * * *` mean, and what makes a backup script production-ready?**
   - It runs daily at 02:00. Production backup scripts should exit on errors (`set -e`), timestamp archives, enforce retention policies to prevent disk exhaustion, and verify restore integrity.
