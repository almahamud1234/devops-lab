# Part 14: Reverse Proxy Routing, Load Balancing & TLS

## Key Concepts
- **Reverse Proxy & Load Balancing:** Routes incoming traffic to backend services and distributes load across multiple upstreams (such as round-robin).
- **Proxy Headers:** `X-Real-IP`, `X-Forwarded-For`, and `X-Forwarded-Proto` preserve original client IP and scheme information behind a proxy.
- **TLS Termination:** Handles HTTPS encryption/decryption at the proxy edge so backend services stay simpler and internal traffic can be managed cleanly.

## Commands & Config Practiced
- Configured Nginx `upstream` pool, `proxy_pass`, and `proxy_set_header` directives.
- Tested multi-request routing and cleaned up temporary processes and lab files.

## Interview Q&A
1. **Why pass `X-Forwarded-For` and `X-Forwarded-Proto` from a reverse proxy?**
   - Without them, backend applications see the proxy's address instead of the original client IP and may not know whether the original client request used HTTPS.
2. **What is TLS termination at the reverse proxy layer?**
   - Decrypting incoming TLS traffic at the edge proxy/load balancer instead of terminating TLS on every individual backend container.
3. **How does Nginx handle an unhealthy upstream target in a load-balanced pool?**
   - It marks failing upstreams according to `max_fails` and `fail_timeout` and routes traffic to healthy backends until recovery.
