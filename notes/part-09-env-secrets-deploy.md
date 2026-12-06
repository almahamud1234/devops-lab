# Part 9: Environment Variables, Secrets & Production Deployment

## Key Concepts
- **Environment Variables:** Configure runtime behavior across environments (`dev`, `staging`, `prod`) without rebuilding images.
- **Secrets Hygiene:** Never commit real credentials or `.env` files to Git; keep `.env` in `.gitignore`, provide `.env.example`, and inject secrets securely via CI/CD or secret stores.
- **Config Validation & Fallbacks:** Use defaults like `${VAR:-default}` carefully and validate rendered configuration with `docker compose config` before deployment.

## Commands Practiced
- `docker compose config`
- `docker compose up --abort-on-container-exit`
- `docker compose down`

## Interview Q&A
1. **Why should `.env` files not be committed to Git, and how are secrets managed in production?**
   - Committed secrets can leak in repository history; `.env` should be gitignored (with `.env.example` as a template) and real secrets should be injected securely at runtime or via CI/CD secret management.
2. **What does `${VAR:-default}` do in Docker Compose?**
   - It uses `VAR` if defined and non-empty, falling back to `default` otherwise.
3. **Why run `docker compose config` before deploying?**
   - It validates syntax and shows the resolved configuration with environment variable substitutions before starting services.
