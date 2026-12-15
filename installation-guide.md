# Installation Guide — Argo CD on the Lab VM

Install Argo CD **v3.6.4** on the single-node cluster from the Kubernetes course, open its UI, and install the `argocd` CLI.

**Assumption:** the Kubernetes lab VM works (`kubectl get nodes` shows `Ready`) and has internet access.

All commands run **inside the VM**, except where marked **(host)**.

---

## Overview

```text
 Step 1   Snapshot: "before-argocd"
 Step 2   Install Argo CD from the official manifest
 Step 3   Open the UI on a NodePort (31443)
 Step 4   Install the argocd CLI
 Step 5   Reliable DNS for the cluster
 Step 6   Verify
 Step 7   Snapshot: "argocd-ready"
```

The files are in the course folder, in [`manifests/`](manifests/):

| File | What it is |
|---|---|
| `argocd-install-v3.6.4.yaml` | The official install manifest of Argo CD v3.6.4, unchanged |
| `argocd-server-nodeport.yaml` | A NodePort Service that opens the UI and API on port 31443 |

Replace `<mount-point>` below with the folder in your VM where the course files are mounted — the folder that contains `manifests`.

> `<mount-point>` is the same shared folder everywhere in the course. In **(VM)** commands use its path in the VM. In **(host)** commands — your clone `<mount-point>/argocd-lab` — use its path on your computer.

---

## Step 1 — Snapshot

Take a VM snapshot named `before-argocd`. If anything goes wrong, go back to it.

---

## Step 2 — Install Argo CD

```bash
mkdir -p ~/labs/argocd-install && cd ~/labs/argocd-install
cp <mount-point>/manifests/argocd-install-v3.6.4.yaml .
cp <mount-point>/manifests/argocd-server-nodeport.yaml .
grep -E '^kind:' argocd-install-v3.6.4.yaml | sort | uniq -c
```

Argo CD expects to live in the namespace `argocd`:

```bash
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts -f argocd-install-v3.6.4.yaml
```

| Flag | Why |
|---|---|
| `-n argocd` | The manifest has no namespace on most objects. They go to `argocd` |
| `--server-side` | The Argo CD CRDs are too big for the `last-applied-configuration` annotation that a normal `apply` writes |
| `--force-conflicts` | Lets this apply take ownership of fields, so the same command also works for upgrades |

Wait until everything runs (2–3 minutes on the first install, while the images download):

```bash
kubectl wait --for=condition=Available deployment --all -n argocd --timeout=300s
kubectl rollout status statefulset/argocd-application-controller -n argocd
kubectl get pods -n argocd
```

Expected: 7 Pods, all `Running`.

> The manifest also creates NetworkPolicies. Flannel ignores them, so they have no effect on our lab.

---

## Step 3 — Open the UI

The `argocd-server` Service is `ClusterIP` — reachable only inside the cluster. Add a NodePort Service next to it (chapter 08 of the Kubernetes course):

```bash
kubectl apply -f argocd-server-nodeport.yaml
kubectl get svc -n argocd argocd-server-nodeport
```

> Port 30443 is already taken by Traefik from the Ingress chapter, so Argo CD uses **31443**.

**(host)** Open `https://<vm-ip>:31443`. The certificate is self-signed, so the browser warns once — accept it.

The user is `admin`. The first password is random and kept in a Secret:

```bash
kubectl get secret argocd-initial-admin-secret -n argocd -o jsonpath='{.data.password}' | base64 -d; echo
```

---

## Step 4 — Install the CLI

Same version as the server. `dpkg --print-architecture` picks `amd64` or `arm64` for your VM:

```bash
ARCH=$(dpkg --print-architecture)
curl -fL --retry 5 -C - -o argocd https://github.com/argoproj/argo-cd/releases/download/v3.6.4/argocd-linux-${ARCH}
curl -fsSL https://github.com/argoproj/argo-cd/releases/download/v3.6.4/cli_checksums.txt | grep "argocd-linux-${ARCH}$" | sed "s/argocd-linux-${ARCH}/argocd/" | sha256sum -c
sudo install -m 555 argocd /usr/local/bin/argocd
rm argocd
argocd version --client --short
```

---

## Step 5 — Reliable DNS for the cluster

Argo CD reaches GitHub from inside the cluster, so it asks CoreDNS for `github.com`. By default CoreDNS forwards to the VM's DNS server. On a VMware NAT network that server (`<subnet>.2`) sometimes returns broken answers, and Argo CD fails with `lookup github.com ... no such host` — the app turns `Unknown` and automatic sync stops.

Check what CoreDNS forwards to:

```bash
kubectl get configmap coredns -n kube-system -o jsonpath='{.data.Corefile}' | grep forward
```

If it says `forward . /etc/resolv.conf`, point it at public DNS servers. Keep a backup first:

```bash
cd ~/labs/argocd-install
kubectl get configmap coredns -n kube-system -o yaml > coredns-backup.yaml
kubectl get configmap coredns -n kube-system -o yaml \
  | sed 's#forward . /etc/resolv.conf#forward . 8.8.8.8 1.1.1.1#' \
  | kubectl apply -f -
kubectl rollout restart deployment coredns -n kube-system
kubectl rollout status deployment coredns -n kube-system
```

`apply` prints a warning about a missing `last-applied-configuration` annotation — harmless. Cluster names (`*.svc.cluster.local`) are still answered by CoreDNS itself; only outside names go to `8.8.8.8` and `1.1.1.1`.

To undo: `kubectl apply -f coredns-backup.yaml`, then restart CoreDNS again.

---

## Step 6 — Verify

```bash
kubectl get pods -n argocd
kubectl get crd | grep argoproj
curl -sk -o /dev/null -w '%{http_code}\n' https://localhost:31443
kubectl get configmap coredns -n kube-system -o jsonpath='{.data.Corefile}' | grep forward
```

| Check | Expected |
|---|---|
| Pods | 7, all `Running` |
| CRDs | `applications`, `applicationsets`, `appprojects` |
| `curl` | `200` |
| CoreDNS | `forward . 8.8.8.8 1.1.1.1` |

---

## Step 7 — Snapshot

Take a VM snapshot named `argocd-ready`.

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `metadata.annotations: Too long` | Applied without `--server-side` | Run the apply again with `--server-side --force-conflicts` |
| Pods stay `ContainerCreating` / `ImagePullBackOff` | No internet in the VM, or slow downloads | Check `curl -I https://quay.io`; wait and look at `kubectl describe pod` |
| `provided port is already allocated` | Another Service uses the NodePort | `kubectl get svc -A \| grep 31443` and pick a free port in the file |
| The UI does not open | Wrong IP, or `http://` instead of `https://` | Use `https://<vm-ip>:31443` |
| `argocd login`: `x509: certificate signed by unknown authority` | Self-signed certificate | Add `--insecure` |
| App `Unknown`, `ComparisonError` … `lookup github.com ... no such host` | CoreDNS forwards to a broken DNS server | Step 5 |
| `argocd`: `Segmentation fault`, or `sha256sum` says `FAILED` | The download was cut off (the file is ~250 MB) | Delete it and download again; install only after `argocd: OK` |

---

## Uninstall

```bash
cd ~/labs/argocd-install
kubectl delete -f argocd-server-nodeport.yaml
kubectl delete -n argocd -f argocd-install-v3.6.4.yaml
kubectl delete namespace argocd
```

Delete all Applications **before** uninstalling. An Application with a finalizer cannot be deleted once its controller is gone.

---

## Further reading

- [Argo CD — Getting started](https://argo-cd.readthedocs.io/en/stable/getting_started/)
- [Argo CD — Installation](https://argo-cd.readthedocs.io/en/stable/operator-manual/installation/)
- [Argo CD v3.6.4 release](https://github.com/argoproj/argo-cd/releases/tag/v3.6.4)
