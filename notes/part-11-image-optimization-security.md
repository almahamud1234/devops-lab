# Part 11: Docker Image Optimization & Container Security

## Key Concepts
- **`.dockerignore`:** Excludes unnecessary or sensitive files (`.git`, `.env`, local docs) from the build context to speed up builds and prevent accidental secret leaks.
- **Multi-stage Builds:** Separates build tools (`AS builder`) from the minimal final runtime image (`COPY --from=builder`), drastically reducing image size and attack surface.
- **Non-root Execution:** Creating and switching to a dedicated non-root user (`USER appuser`) limits privilege escalation risks inside containers.

## Commands Practiced
- `docker build -t opt-demo:v1 .`
- `docker run --rm opt-demo:v1`
- `docker images opt-demo:v1`
- `docker rmi opt-demo:v1`

## Interview Q&A
1. **Why use multi-stage Docker builds?**
   - They keep build compilers and temporary dependencies out of the final production image, resulting in smaller images, faster deployments, and a smaller attack surface.
2. **Why avoid running containers as `root`?**
   - Running as a non-root user enforces least privilege and reduces the impact if an application vulnerability or container breakout occurs.
3. **What is the purpose of `.dockerignore`?**
   - It prevents unneeded or sensitive files from being sent to the Docker daemon during `docker build`, improving build speed and security.
