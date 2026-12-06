# Architecture

```mermaid
flowchart LR
    User[Browser or health checker] -->|HTTPS :443| Ingress[NGINX Ingress]
    Ingress -->|HTTP inside cluster| Service[ClusterIP Service :80]
    Service --> Pod1[Wisecow pod :4499]
    Service --> Pod2[Wisecow pod :4499]

    Push[Commit to main] --> Actions[GitHub Actions]
    Actions --> Tests[Unit tests]
    Tests --> Build[Build container]
    Build --> Registry[GHCR]
    Registry --> Deploy[Optional Kubernetes deploy]
    Deploy --> Service
```

## Request path

The browser connects to the NGINX Ingress over HTTPS. cert-manager provisions a certificate into the `wisecow-tls` Secret. The Ingress terminates TLS and forwards HTTP to the ClusterIP Service; Kubernetes routes each request to a healthy Wisecow pod. The pods run as a non-root UID, have a read-only root filesystem, drop Linux capabilities, and do not receive a service-account token.

The Wisecow process listens on port 4499. Readiness and liveness use TCP probes so Kubernetes can detect a process that is not accepting connections.

## Build and deployment path

Pull requests run the unit tests and build the image without pushing it. A push to `main` runs the same checks, then publishes an immutable commit-SHA tag to GHCR. If the repository variable `ENABLE_K8S_DEPLOY` is set to `true`, a separate job uses the `KUBECONFIG_B64` secret to update the Kubernetes Deployment and wait for the rollout.

The deployment job is disabled by default. This lets the build workflow work before a cluster credential is configured.
