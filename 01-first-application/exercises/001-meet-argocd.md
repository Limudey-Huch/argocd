# Exercise 001 — Meet Argo CD

**Chapter:** 01 Your First Application | **Time:** ~10 min

## Goal

See that Argo CD is ordinary Kubernetes objects: a few Pods and three new resource types. Log in to the UI and the CLI.

**Needs:** Argo CD installed ([installation guide](../../installation-guide.md)).

## Tasks

**1. (VM)** List the parts of Argo CD:

```bash
kubectl get deploy,statefulset -n argocd
```

**2. (VM)** List the new resource types Argo CD added to the API:

```bash
kubectl get crd | grep argoproj
kubectl api-resources --api-group=argoproj.io
```

**3. (VM)** Read the first admin password and log in with the CLI. `--insecure` accepts the self-signed certificate of the lab:

```bash
ARGO_PASS=$(kubectl get secret argocd-initial-admin-secret -n argocd -o jsonpath='{.data.password}' | base64 -d)
argocd login localhost:31443 --username admin --password "$ARGO_PASS" --insecure
argocd app list
```

**4. (host)** Open the UI at `https://<vm-ip>:31443`, accept the certificate warning, and log in as `admin` with the same password. To see the password again on the VM:

```bash
echo "$ARGO_PASS"
```

## Questions

1. Which Argo CD part is a StatefulSet, and which Deployment serves the UI and the API?
2. Which three resource types did Argo CD add? What are their short names?
3. What did `argocd app list` print? Why?
4. Where does the CLI talk to — the Kubernetes API or the Argo CD API?

<details>
<summary>Solution</summary>

1. `argocd-application-controller` is the StatefulSet: it is the controller that compares Git with the cluster. `argocd-server` serves the UI and the API. The others: `argocd-repo-server` (clones Git and renders the YAML), `argocd-redis` (cache), `argocd-applicationset-controller`, `argocd-dex-server` (login with external accounts) and `argocd-notifications-controller`.
2. `applications` (`app`), `appprojects` (`appproj`) and `applicationsets` (`appset`). Each one is just a new `kind` in the API (chapter 03 of the Kubernetes course), and Argo CD's controllers watch it.
3. Only the column headers. There are no Applications yet.
4. The Argo CD API (`argocd-server`, on NodePort 31443). `kubectl` talks to the Kubernetes API. The UI and the CLI use the same Argo CD API.

</details>

## Cleanup

None.
