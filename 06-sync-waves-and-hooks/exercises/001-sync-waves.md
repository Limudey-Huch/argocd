# Exercise 001 — Sync Waves

**Chapter:** 06 Sync Waves and Hooks | **Time:** ~15 min

## Goal

Deploy a small app in three waves — namespace, then `db`, then `api` — and prove from timestamps that Argo CD waited for each wave to be healthy. On the way, fix the "project does not exist" race from chapter 05.

**Needs:** `root` from chapter 03.

## Tasks

**1. (host)** The app. `db` becomes ready only after 20 seconds, so the wait is easy to see:

```bash
cd <mount-point>/argocd-lab
mkdir -p workloads/orders
cat > workloads/orders/namespace.yaml <<'EOF'
apiVersion: v1
kind: Namespace
metadata:
  name: orders
  annotations:
    argocd.argoproj.io/sync-wave: "-1"
EOF
cat > workloads/orders/db.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: db
  namespace: orders
spec:
  replicas: 1
  selector:
    matchLabels:
      app: db
  template:
    metadata:
      labels:
        app: db
    spec:
      containers:
        - name: nginx
          image: nginx:1.27
          readinessProbe:
            httpGet:
              path: /
              port: 80
            initialDelaySeconds: 20
---
apiVersion: v1
kind: Service
metadata:
  name: db
  namespace: orders
spec:
  selector:
    app: db
  ports:
    - port: 80
EOF
cat > workloads/orders/api.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
  namespace: orders
  annotations:
    argocd.argoproj.io/sync-wave: "1"
spec:
  replicas: 1
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
        - name: nginx
          image: nginx:1.27
---
apiVersion: v1
kind: Service
metadata:
  name: api
  namespace: orders
  annotations:
    argocd.argoproj.io/sync-wave: "1"
spec:
  selector:
    app: api
  ports:
    - port: 80
EOF
```

| Annotation | Meaning |
|---|---|
| `argocd.argoproj.io/sync-wave: "-1"` | Apply in wave -1. The value is a string, and may be negative |
| (none) | Wave `0` |
| `argocd.argoproj.io/sync-wave: "1"` | Apply only after every object in the lower waves is **healthy** |

**2. (host)** The project and the Application. The project gets wave `-1`, so `root` creates it before the Application:

```bash
cat > control/projects/orders-team.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: orders-team
  namespace: argocd
  annotations:
    argocd.argoproj.io/sync-wave: "-1"
spec:
  description: Apps of the orders team
  sourceRepos:
    - $(git remote get-url origin)
  destinations:
    - server: https://kubernetes.default.svc
      namespace: orders
  clusterResourceWhitelist:
    - group: ""
      kind: Namespace
EOF
cat > control/apps/orders.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: orders
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: orders-team
  source:
    repoURL: $(git remote get-url origin)
    targetRevision: main
    path: workloads/orders
  destination:
    server: https://kubernetes.default.svc
    namespace: orders
  syncPolicy:
    automated:
      enabled: true
      selfHeal: true
      prune: true
EOF
git add control workloads/orders
git commit -m "Add orders in sync waves"
git push
```

**3. (VM)** Refresh `root`, wait for `orders`, and check the order at the `root` level:

```bash
argocd app get root --refresh > /dev/null
sleep 10
argocd app wait orders --health --timeout 180 > /dev/null
kubectl get application orders -n argocd -o jsonpath='{.status.conditions[*].message}{"\n"}'
kubectl get appproject orders-team -n argocd -o jsonpath='project: {.metadata.creationTimestamp}{"\n"}'
kubectl get application orders -n argocd -o jsonpath='app:     {.metadata.creationTimestamp}{"\n"}'
```

**4. (VM)** Check the order inside `orders`: when `db` became ready, and when `api` was created:

```bash
kubectl get pods -n orders -l app=db -o jsonpath='db ready:    {.items[0].status.conditions[?(@.type=="Ready")].lastTransitionTime}{"\n"}'
kubectl get deploy -n orders -o custom-columns=NAME:.metadata.name,CREATED:.metadata.creationTimestamp
```

## Questions

1. Did `orders` report `Application referencing project … which does not exist`, like `shop-dev` in chapter 05? Why not?
2. When was `db` created, when was it ready, and when was `api` created?
3. `db` and `api` are in different waves. What did Argo CD wait for between them — the object to exist, or something more?
4. Why does the namespace have wave `-1`?

<details>
<summary>Solution</summary>

1. No — the conditions are empty. In the test run the project was created 2 seconds before the Application. `root` applies wave `-1` (the project) first, waits for it to be healthy, and only then applies wave `0` (the Application).
2. In the test run: `db` created at `16:14:00`, ready at `16:14:21`, `api` created at `16:14:21` — the same second `db` became ready.
3. For the whole wave to be **healthy**, not just to exist. A Deployment is healthy when its Pods are ready, so the 20-second readiness delay held back `api`.
4. Everything else lives in it. Applying it in the lowest wave means the namespace exists before any object is sent into it. (Argo CD also puts Namespaces first on its own; the wave makes the intent visible.)

</details>

## Cleanup

None. The next exercises use `orders`.
