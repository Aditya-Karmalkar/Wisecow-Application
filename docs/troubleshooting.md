# Troubleshooting

## Container exits with “Required command not found”

The Docker image installs `fortune`, `cowsay`, and `nc`. If running outside the image, install the equivalent packages and confirm `/usr/games` is on `PATH` for `fortune` and `cowsay`.

## The service is reachable locally but not through Kubernetes

Check that the pods are Ready, the Service selector matches the pod label, and the Service target port is 4499:

```bash
kubectl -n wisecow get pods,service,endpoints
kubectl -n wisecow logs deployment/wisecow
```

The Ingress requires an installed controller. The manifests use `ingressClassName: nginx`.

## Certificate is not Ready

Confirm that cert-manager is running, the `letsencrypt-prod` ClusterIssuer is Ready, the DNS record points to the Ingress Controller, and inbound port 80 is reachable for HTTP-01 validation:

```bash
kubectl get clusterissuer letsencrypt-prod
kubectl -n wisecow describe certificate wisecow-tls
kubectl -n wisecow get challenges,orders
```

Do not use `wisecow.example.com` as a real certificate hostname; replace it first.

## GitHub Actions does not publish an image

Check that the workflow ran on `main`, that the test job passed, and that the repository Actions token has package write permission. Pull-request builds are intentionally not pushed to GHCR.

## The deployment job is skipped

The job is disabled unless the repository variable `ENABLE_K8S_DEPLOY` is exactly `true` and the ref is `main`. Configure the `KUBECONFIG_B64` secret as described in the deployment guide.

## The cluster cannot pull the GHCR image

Set the GHCR package visibility to public, or create an image-pull Secret and reference it from the Deployment. Confirm that the image name uses the lowercase GitHub owner and the commit SHA tag produced by the workflow.
