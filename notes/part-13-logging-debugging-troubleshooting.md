# Part 13: Container Logging, Debugging & Troubleshooting

## Key Concepts
- **Structured Troubleshooting Flow:** Check container state (`docker ps -a`) -> inspect application logs (`docker logs`) -> check metadata/exit codes (`docker inspect`) -> test inside container (`docker exec`).
- **Common Exit Codes:** `0` (clean exit), `1` (application/config error), `137` (`SIGKILL` / often Out-Of-Memory `OOMKilled`), `143` (`SIGTERM` graceful stop).
- **Disk & Resource Hygiene:** Use `docker system df` and `docker system prune` when builds fail due to exhausted disk space.

## Commands Practiced
- `docker ps -a --filter "name=broken-web"`
- `docker logs broken-web`
- `docker inspect broken-web --format='State: {{.State.Status}}, ExitCode: {{.State.ExitCode}}'`
- `docker rm -f broken-web`

## Interview Q&A
1. **A container keeps restarting or exits immediately. How do you troubleshoot it?**
   - Check `docker ps -a` for the exit code, run `docker logs <container>` to read startup errors, and run `docker inspect <container>` to check `State.Error`, `OOMKilled`, mounts, and environment variables.
2. **What does Exit Code 137 usually indicate in Docker?**
   - The container received `SIGKILL`, most commonly because it exceeded its memory limit and was terminated by the Linux OOM killer (`OOMKilled: true`).
3. **How do you debug networking or file issues inside a running container?**
   - Use `docker exec -it <container> sh` (or `bash`) to inspect mounted paths, environment variables, DNS resolution, and connectivity to upstream services.
