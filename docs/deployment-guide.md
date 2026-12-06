# Deployment guide

## Requirements

- A Kubernetes cluster and a `kubectl` context with permission to create the `wisecow` namespace and its resources.
- An NGINX Ingress Controller.
- cert-manager installed with its CRDs.
- A DNS name whose A/AAAA record points to the Ingress Controller.
- A GitHub repository with Actions and GHCR package publishing enabled.

## Configure the hostname and email

Replace `wisecow.example.com` in `kubernetes/ingress.yaml` and `kubernetes/certificate.yaml` with the real DNS name. Replace `your-email@example.com` in `kubernetes/clusterissuer.yaml` with an email address used for ACME certificate notices.

The Let's Encrypt HTTP-01 challenge requires the DNS name to resolve publicly to the Ingress Controller and inbound HTTP on port 80 to reach it. A placeholder hostname will not receive a certificate.

## Apply the cluster resources

First install ingress-nginx and cert-manager using their documented installation procedures. Use an administrator context once to create the namespace, the namespace-scoped CI identity, and the ClusterIssuer:

```bash
kubectl apply -f kubernetes/namespace.yaml
kubectl apply -f kubernetes/deploy-rbac.yaml
kubectl apply -f kubernetes/clusterissuer.yaml
```

Then apply the application resources:

```bash
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
kubectl apply -f kubernetes/certificate.yaml
kubectl apply -f kubernetes/ingress.yaml
```

For a manual local image, edit the image in `kubernetes/deployment.yaml` to your registry path before applying it. Check that the certificate becomes ready:

```bash
kubectl -n wisecow get pods,service,ingress,certificate
kubectl -n wisecow describe certificate wisecow-tls
```

## Configure GitHub Actions

1. Push this project to a GitHub repository with `main` as its deployment branch.
2. After the first successful GHCR push, open the package settings and make the image public, or configure an image-pull secret in Kubernetes.
3. Create the repository variable `ENABLE_K8S_DEPLOY` with value `true` to enable automatic deployment.
4. Use the `wisecow-deployer` ServiceAccount and namespace-scoped Role in `kubernetes/deploy-rbac.yaml` for CI. Create the namespace and ClusterIssuer separately with an administrator context. Configure the kubeconfig with a short-lived credential and rotate it when it expires.
5. Encode that service account's kubeconfig as base64 and save it as the Actions secret `KUBECONFIG_B64`.
6. Push a change to `main`. The workflow runs tests, publishes the image, applies the namespaced resources, and waits for the rollout.

Keep the kubeconfig out of Git and do not use an administrator kubeconfig as a CI secret.

## TLS behavior

TLS is provided from the public client to the NGINX Ingress. The Ingress redirects HTTP to HTTPS and reads the certificate from `wisecow-tls`. Traffic from the Ingress to the pod is HTTP within the cluster network. If the environment requires end-to-end TLS, add a service mesh or a TLS-capable application server and configure the Ingress upstream accordingly.
