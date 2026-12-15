# Exercise 003 — Your First Application

**Chapter:** 01 Your First Application | **Time:** ~15 min

## Goal

Push a small app to Git, point an Application at it, and sync. See the status go from `OutOfSync` to `Synced` and `Healthy`.

**Needs:** the repository connected in exercise 002.

## Tasks

**1. (host)** Add the app to the repository: a Namespace, a Deployment and a Service:

```bash
cd <mount-point>/argocd-lab
mkdir -p workloads/web
cat > workloads/web/namespace.yaml <<'EOF'
apiVersion: v1
kind: Namespace
metadata:
  name: web
EOF
cat > workloads/web/deployment.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  namespace: web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.27
          ports:
            - containerPort: 80
EOF
cat > workloads/web/service.yaml <<'EOF'
apiVersion: v1
kind: Service
metadata:
  name: web
  namespace: web
spec:
  selector:
    app: web
  ports:
    - port: 80
EOF
```

**2. (host)** Commit and push. Only what is pushed exists for Argo CD:

```bash
git add workloads/web
git commit -m "Add the web app"
git push
```

**3. (VM)** Write the Application and apply it:

```bash
cd ~/labs/01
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
EOF
kubectl apply -f web-app.yaml
```

`apply` prints a `Warning` about the finalizer name. It is harmless: this is the official name that Argo CD looks for.

| Field | Meaning |
|---|---|
| `metadata.namespace: argocd` | Applications live in Argo CD's namespace, not in the app's namespace |
| `finalizers` | When the Application is deleted, delete the app's objects too |
| `project` | The policy group. `default` allows everything (chapter 04) |
| `source.repoURL` / `targetRevision` / `path` | **Where from:** which repository, which branch, which folder |
| `destination.server` / `namespace` | **Where to:** this cluster, and the namespace for objects that do not set one |
| no `syncPolicy` | Manual sync: Argo CD compares, but changes nothing until you sync |

**4. (VM)** Look before you sync:

```bash
kubectl get application web -n argocd
kubectl get namespace web
```

**5. (VM)** Sync, look right away, then wait for the Pods and look again. Open the `web` app in the UI too:

```bash
argocd app sync web | grep -E '^ +(Namespace|Service|Deployment)|^apps'
kubectl get application web -n argocd
argocd app wait web --health --timeout 120 > /dev/null
kubectl get application web -n argocd
kubectl get deploy,svc -n web
```

## Questions

1. Before the sync, what were the `SYNC STATUS` and `HEALTH STATUS`? Did namespace `web` exist?
2. Why did nothing happen until you ran `argocd app sync`?
3. Right after the sync, and after `argocd app wait`, what were the two statuses?
4. In the UI tree, which objects did Argo CD create, and which ones did Kubernetes create?

<details>
<summary>Solution</summary>

1. `OutOfSync` and `Missing`. The namespace did not exist (`NotFound`). Argo CD had already read Git and compared it with the cluster: the objects are in Git but not in the cluster.
2. The Application has no `syncPolicy`, so syncing is manual. Argo CD reports the difference but does not act on it. Chapter 02 turns on automatic sync.
3. Right after the sync: usually `Synced` and `Progressing` — the cluster already matches Git, but the Pods are still starting. After the wait: `Synced` and `Healthy`. Sync is done when the objects are applied; health follows when they work.
4. Argo CD applied the three objects from Git: Namespace, Deployment, Service. The ReplicaSet, the Pods and the EndpointSlice were created by Kubernetes controllers, as in the Kubernetes course. The UI shows them because it follows `ownerReferences`.

</details>

## Cleanup

None. Keep the app for the next exercises.
