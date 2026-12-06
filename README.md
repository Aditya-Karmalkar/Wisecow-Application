# AccuKnox DevOps Trainee Practical Assessment

**Candidate:** Aditya Karmalkar

This repository packages the Wisecow Bash app for Kubernetes, adds TLS at an NGINX Ingress, and defines a GitHub Actions workflow for tests, image publishing, and optional cluster deployment. It also includes two operational scripts: a Linux system monitor and an HTTP application health checker.

## Repository layout

```text
AccuKnox-DevOps-Assessment/
├── .github/workflows/ci-cd.yml
├── wisecow/wisecow.sh
├── kubernetes/
│   ├── namespace.yaml
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── ingress.yaml
│   ├── certificate.yaml
│   ├── clusterissuer.yaml
│   └── deploy-rbac.yaml
├── scripts/
│   ├── system_health_monitor.py
│   └── application_health_checker.py
├── tests/
├── docs/
├── Dockerfile
├── requirements.txt
└── README.md
```

## Run the app locally

Docker is the simplest way to try Wisecow:

```bash
docker build -t wisecow:local .
docker run --rm -p 4499:4499 wisecow:local
```

Open `http://localhost:4499`. The image installs `fortune`, `cowsay`, and OpenBSD netcat, runs as an unprivileged user, and serves one request at a time on port 4499.

## Run the two monitoring scripts

Install the one third-party Python dependency:

```bash
python -m pip install -r requirements.txt
```

The system monitor is intended for Linux. It checks CPU, memory, disk usage, and running process count. It writes alerts to the console and can also write them to a log file:

```bash
python scripts/system_health_monitor.py --log-file health.log
python scripts/system_health_monitor.py --once --cpu-threshold 80 --memory-threshold 85 --disk-threshold 90 --process-threshold 500
```

It checks once per minute by default. Use `--once` for a single snapshot.

The application checker makes an HTTP GET request and compares the response code with the expected code:

```bash
python scripts/application_health_checker.py http://localhost:4499 --expected-status 200
```

It exits with code `0` when the application is up and `1` when it is down, so it can be used in a shell or scheduler.

Run the unit tests with:

```bash
python -m unittest discover -s tests -v
```

The GitHub Actions workflow runs this command before building the image.

## Kubernetes and TLS

The Kubernetes manifests create two non-root Wisecow replicas behind a ClusterIP Service. The Ingress redirects HTTP to HTTPS. cert-manager requests and renews the certificate using the `letsencrypt-prod` ClusterIssuer.

Before applying the TLS manifests, follow [the deployment guide](docs/deployment-guide.md) to replace `wisecow.example.com` and `your-email@example.com`, configure DNS, and install ingress-nginx and cert-manager. The app itself speaks HTTP inside the cluster; TLS terminates at the Ingress.

## CI/CD

On pushes to `main`, GitHub Actions runs the Python tests, builds the container, and pushes the commit-SHA image to GitHub Container Registry (GHCR). Pull requests run tests and build the image without publishing it.

Automatic Kubernetes deployment is opt-in. Set the repository variable `ENABLE_K8S_DEPLOY` to `true` and add a base64-encoded, namespace-scoped kubeconfig as the `KUBECONFIG_B64` Actions secret. The workflow applies the manifests and waits for the rollout. The namespace, Ingress controller, cert-manager, and ClusterIssuer must already exist; see the [deployment guide](docs/deployment-guide.md).

After the first package push, set the GHCR package visibility to public if the cluster should pull the image without an image-pull secret.

## Source and security notes

The Wisecow source is based on [nyrahul/wisecow](https://github.com/nyrahul/wisecow) and retains its Apache-2.0 license. The response handling and container setup were adjusted for this assessment.

The application is intentionally a small demo. It has no authentication and returns a random fortune to anyone who reaches the endpoint. Keep the service behind the Ingress and add authentication or network restrictions before exposing it for any sensitive use.
