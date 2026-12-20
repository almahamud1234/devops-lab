# Part 7: Docker Volumes & Persistent Data

## Key Concepts
- **Ephemeral Storage:** Data written inside a container's writable layer is lost when the container is removed.
- **Named Volume:** Managed directly by Docker (`/var/lib/docker/volumes/`). Survives container removal and recreation. Best for production databases and persistent application data.
- **Bind Mount:** Maps a specific host directory or file directly into a container (`-v /host/path:/container/path`). Best for local development and mounting configuration files (often with `:ro`).

## Commands Practiced
- `docker volume create lab-data`
- `docker volume inspect lab-data`
- `docker run --rm -v lab-data:/app/data alpine ...`
- `docker volume rm lab-data`
- `docker system prune -af`

## Interview Q&A
1. **Difference between Named Volume and Bind Mount?**
   - Named Volumes are managed by Docker and independent of host directory structure (best for databases/production). Bind Mounts depend on specific host paths (best for local dev and config files).
2. **Difference between `docker compose down` and `docker compose down -v`?**
   - `down` removes containers and networks while preserving Named Volumes. `down -v` also deletes Named Volumes, which can cause permanent data loss in production.
