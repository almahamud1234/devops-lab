# Part 8: Docker Networks & Container Communication

## Key Concepts
- **User-defined Bridge Network:** Provides built-in DNS resolution so containers communicate by container or service name rather than fragile IP addresses.
- **Default Bridge Network:** Lacks automatic container-name DNS resolution and shares a single default bridge space across containers.
- **Network Isolation:** Containers on separate networks cannot reach each other directly by default, reducing attack surface between frontend, backend, and database tiers.
- **Dynamic Network Attachment:** `docker network connect` attaches a running container to an additional network without recreating it.

## Commands Practiced
- `docker network create lab-net`
- `docker network ls`
- `docker run -d --name app-backend --network lab-net alpine sleep 300`
- `docker run --rm --network lab-net alpine ping -c 2 app-backend`
- `docker network create isolated-net`
- `docker network inspect lab-net ...`
- `docker network connect isolated-net app-backend`
- `docker rm -f app-backend`
- `docker network rm lab-net isolated-net`

## Interview Q&A
1. **Why prefer a user-defined bridge network over the default bridge network?**
   - User-defined bridge networks offer automatic DNS name resolution and better isolation, so containers can reach each other by name even if container IPs change on recreation.
2. **How do containers on isolated networks communicate when needed?**
   - Either attach a container to a second network using `docker network connect <network> <container>` or place a shared service (such as a reverse proxy or API layer) across both networks while keeping sensitive tiers isolated.
3. **How do multi-tier networks work in Docker Compose?**
   - Declare networks at the top-level `networks:` block and assign only the required network(s) to each service so external or frontend layers cannot directly reach internal databases.
