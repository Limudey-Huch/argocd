# Exercise 001 — The Root Application

**Chapter:** 03 The Root Application | **Time:** ~20 min

## Goal

Move the `web` Application into Git, add a `root` Application that reads it, and create `root` once — the only `kubectl apply` of this chapter.

**Needs:** the `argocd-lab` repository with `workloads/web` (chapter 02), the repository Secret (chapter 01), and no `web` Application in the cluster (`kubectl get application -n argocd` is empty).

## Tasks

**1. (host)** Write the `web` Application into the repository, under `control/apps/`. The heredoc has no quotes around `EOF`, so the shell fills in your repository URL:

```bash
cd <mount-point>/argocd-lab
git remote get-url origin
mkdir -p control/apps
cat > control/apps/web.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: web
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: default
  source:
    repoURL: $(git remote get-url origin)
    targetRevision: main
    path: workloads/web
  destination:
    server: https://kubernetes.default.svc
    namespace: web
  syncPolicy:
    automated:
      enabled: true
      selfHeal: true
      prune: true
EOF
```

The URL must be `https://github.com/<your-user>/argocd-lab.git`, exactly as in the repository Secret. If you cloned with SSH (`git@github.com:...`), write the `https://` URL by hand.

**2. (host)** Write the `root` Application. It does not deploy an app — it deploys the **folder of Applications**:

```bash
mkdir -p bootstrap
cat > bootstrap/root.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: root
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: default
  source:
    repoURL: $(git remote get-url origin)
    targetRevision: main
    path: control
    directory:
      recurse: true
  destination:
    server: https://kubernetes.default.svc
    namespace: argocd
  syncPolicy:
    automated:
      enabled: true
      selfHeal: true
      prune: true
EOF
git add bootstrap control
git commit -m "Add the root Application and move web into Git"
git push
```

| Field | Meaning |
|---|---|
| `source.path: control` | Read the folder of Argo CD objects, not a workload |
| `directory.recurse: true` | Include subfolders (`control/apps/`, and `control/projects/` in chapter 04) |
| `destination.namespace: argocd` | The objects it deploys are Applications, and they live in `argocd` |
| `selfHeal` / `prune` | Keep the Applications equal to Git, and delete an Application whose file was removed |

**3. (VM)** The VM needs the exact file that is in Git. Make a read-only clone with Argo CD's token — it can read, but it can never push:

```bash
mkdir -p ~/labs/03 && cd ~/labs/03
source ~/labs/argocd.env
git clone --depth 1 "https://${GITHUB_USER}:$(cat ~/.argocd-lab-token)@github.com/${GITHUB_USER}/argocd-lab.git" repo
ls repo/bootstrap repo/control/apps
```

**4. (VM)** Cross the one manual step — the bootstrap — and watch what follows:

```bash
kubectl apply -f repo/bootstrap/root.yaml
sleep 20
kubectl get applications -n argocd
kubectl get deploy,svc -n web
```

## Questions

1. Which Applications exist now? Which one did you create, and which one did Argo CD create?
2. Follow the chain: which object reconciles which?
3. Why can't Git create `root` by itself?
4. Why apply the file from a clone of Git, and not from a file you write on the VM?

<details>
<summary>Solution</summary>

1. `root` and `web`, both `Synced` and `Healthy`. You created `root`. Argo CD created `web`, because `root` found `control/apps/web.yaml` in Git.
2. `root` → reads `control/` → creates the `web` Application → reads `workloads/web` → creates the Namespace, Deployment and Service → the Deployment controller creates the Pods. Same mechanism at every step, different folder.
3. Argo CD only reads Git for Applications that already exist. Before `root`, nothing watches the repository. Someone has to create the first watcher by hand — this is the **bootstrap**.
4. So that the one manual step applies exactly what is in Git. A file typed on the VM could differ from Git; then `root` would undo the difference (self-heal) — or, worse, the cluster would start from something nobody reviewed.

</details>

## Cleanup

None. Keep `root` running for the rest of the course.
