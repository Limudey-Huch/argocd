# Exercise 001 — Automatic Sync

**Chapter:** 02 Sync Policies | **Time:** ~15 min

## Goal

Turn on automatic sync and see what it does — and what it does not do: it follows **Git**, but it does not touch a live edit.

**Needs:** the `argocd-lab` repository and the repository Secret from chapter 01, with `workloads/web` in the repository.

## Tasks

**1. (VM)** Write the Application, now with a `syncPolicy`, and apply it. No `argocd app sync` this time:

```bash
mkdir -p ~/labs/02 && cd ~/labs/02
source ~/labs/argocd.env
cat > web-app.yaml <<EOF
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
    repoURL: ${REPO_URL}
    targetRevision: main
    path: workloads/web
  destination:
    server: https://kubernetes.default.svc
    namespace: web
  syncPolicy:
    automated:
      enabled: true
      selfHeal: false
      prune: false
EOF
kubectl apply -f web-app.yaml
argocd app wait web --health --timeout 120 > /dev/null
kubectl get application web -n argocd
kubectl get deployment web -n web
```

| Field | Meaning |
|---|---|
| `automated.enabled: true` | Sync by itself whenever Git has a new commit that differs from the cluster |
| `selfHeal: false` | Do **not** undo live changes (exercise 002) |
| `prune: false` | Do **not** delete objects that were removed from Git (exercise 003) |

**2. (host)** Change Git: scale to 4.

```bash
cd <mount-point>/argocd-lab
sed -i.bak 's/replicas: 3/replicas: 4/' workloads/web/deployment.yaml && rm workloads/web/deployment.yaml.bak
git commit -am "Scale web to 4"
git push
```

**3. (VM)** Make Argo CD read Git now, instead of waiting for its timer. Then look — without syncing:

```bash
argocd app get web --refresh > /dev/null
sleep 5
kubectl get deployment web -n web
argocd app history web
```

**4. (VM)** Now a live edit, against Git:

```bash
kubectl scale deployment web -n web --replicas=1
sleep 15
kubectl get application web -n argocd
kubectl get deployment web -n web
```

## Questions

1. In task 1, who synced the app?
2. After task 3, how many replicas were there? What does the history show?
3. After task 4, what were the sync status and the replicas? Why did automatic sync not fix it?

<details>
<summary>Solution</summary>

1. Argo CD itself. The app was `OutOfSync`, and the automatic policy synced it without a command.
2. 4. The history has a new line with the commit `Scale web to 4` — a sync that nobody ran by hand.
3. `OutOfSync`, and 1 replica. Automatic sync reacts to a **new commit** in Git. The cluster changed, Git did not, so there was nothing new to deploy. Argo CD **reports** the drift, but with `selfHeal: false` it does not undo it.

</details>

## Cleanup

None. Keep the app and the drift for the next exercise.
