# Part 12: Container Health Checks, Restart Policies & Resource Limits

## Key Concepts
- **Health Checks (`healthcheck`):** Periodically probes whether the application inside a container is actually responding (`healthy` vs `unhealthy`), not just whether the process is running.
- **Restart Policies (`unless-stopped`):** Automatically restarts containers after crashes or host reboots unless explicitly stopped by an administrator.
- **Resource Limits (`mem_limit`, `cpus`):** Caps memory and CPU consumption per container so a single misbehaving service cannot exhaust host resources.

## Commands Practiced
- `docker compose up -d`
- `docker ps` (verifying `(healthy)` status)
- `docker stats --no-stream` (verifying memory/CPU usage and limits)
- `docker compose down`

## Interview Q&A
1. **What is the difference between a container being `Up` and being `healthy`?**
   - `Up` only means the main PID is running; `healthy` means the configured `healthcheck` command succeeded, confirming the service is actually functional.
2. **Why set `mem_limit` and `cpus` on production containers?**
   - To prevent a memory leak or CPU spike in one container from starving other services or crashing the entire host (noisy neighbor problem).
3. **When does `restart: unless-stopped` NOT restart a container?**
   - When the container was manually stopped using `docker stop` or `docker compose down`, even after a Docker daemon or host reboot.
