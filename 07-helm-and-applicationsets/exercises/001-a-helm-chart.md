# Exercise 001 — A Helm Chart

**Chapter:** 07 Helm and ApplicationSets | **Time:** ~15 min

## Goal

Write a small Helm chart, deploy it with an Application, and see that Argo CD renders it — no `helm install`, no Helm release.

**Needs:** `root` from chapter 03.

## Tasks

**1. (host)** The chart. Values in `values.yaml`, templates that use them. `region` has no default — the chart refuses to render without one:

```bash
cd <mount-point>/argocd-lab
mkdir -p workloads/store/chart/templates
cat > workloads/store/chart/Chart.yaml <<'EOF'
apiVersion: v2
name: store
version: 0.1.0
EOF
cat > workloads/store/chart/values.yaml <<'EOF'
replicaCount: 1
image: nginx:1.27
region: ""
EOF
cat > workloads/store/chart/templates/namespace.yaml <<'EOF'
apiVersion: v1
kind: Namespace
metadata:
  name: {{ .Release.Namespace }}
  annotations:
    argocd.argoproj.io/sync-wave: "-1"
EOF
cat > workloads/store/chart/templates/configmap.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: store-config
  namespace: {{ .Release.Namespace }}
data:
  REGION: {{ required "region is required" .Values.region | quote }}
EOF
cat > workloads/store/chart/templates/deployment.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: store
  namespace: {{ .Release.Namespace }}
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      app: store
  template:
    metadata:
      labels:
        app: store
    spec:
      containers:
        - name: nginx
          image: {{ .Values.image }}
          envFrom:
            - configMapRef:
                name: store-config
---
apiVersion: v1
kind: Service
metadata:
  name: store
  namespace: {{ .Release.Namespace }}
spec:
  selector:
    app: store
  ports:
    - port: 80
EOF
```

| In the chart | Meaning |
|---|---|
| `Chart.yaml` | The chart's name and version. Its presence makes the folder a chart |
| `values.yaml` | Default values |
| `{{ .Values.replicaCount }}` | Replaced by a value when the chart is rendered |
| `{{ .Release.Namespace }}` | The namespace it is rendered for — the Application's destination |
| `required "…" .Values.region` | Stop with this message if `region` is empty |

**2. (host)** A project for every `store` namespace, and one Application. The Application gives `region` itself:

```bash
cat > control/projects/store-team.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: store-team
  namespace: argocd
  annotations:
    argocd.argoproj.io/sync-wave: "-1"
spec:
  description: Apps of the store team
  sourceRepos:
    - $(git remote get-url origin)
  destinations:
    - server: https://kubernetes.default.svc
      namespace: store*
  clusterResourceWhitelist:
    - group: ""
      kind: Namespace
EOF
cat > control/apps/store.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: store
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: store-team
  source:
    repoURL: $(git remote get-url origin)
    targetRevision: main
    path: workloads/store/chart
    helm:
      valuesObject:
        region: lab
  destination:
    server: https://kubernetes.default.svc
    namespace: store
  syncPolicy:
    automated:
      enabled: true
      selfHeal: true
      prune: true
EOF
git add control workloads/store
git commit -m "Add the store chart, project and Application"
git push
```

| Field | Meaning |
|---|---|
| `destinations.namespace: store*` | Any namespace whose name starts with `store` |
| `source.helm.valuesObject` | Values given in the Application, on top of `values.yaml` |

**3. (VM)** Refresh `root`, wait for `store`, and look at what was rendered:

```bash
argocd app get root --refresh > /dev/null
sleep 10
argocd app wait store --health --timeout 180 > /dev/null
kubectl get application store -n argocd -o custom-columns=NAME:.metadata.name,SOURCE-TYPE:.status.sourceType,SYNC:.status.sync.status,HEALTH:.status.health.status
kubectl get deploy,svc,cm -n store
kubectl get cm store-config -n store -o jsonpath='{.data}{"\n"}'
kubectl get secrets -n store
```

## Questions

1. What source type did Argo CD detect? How?
2. Where did the value of `REGION` come from?
3. `helm install` keeps a record of each release in a Secret. Is there one here? What does that tell you about how Argo CD uses Helm?

<details>
<summary>Solution</summary>

1. `Helm`. The path has a `Chart.yaml`, so the repo-server rendered it with `helm template`.
2. From the Application: `valuesObject` set `region: lab`, on top of the empty default in `values.yaml`. Without it the render stops with `region is required`.
3. No — `No resources found in store namespace`. Argo CD runs only `helm template`: Helm turns the chart into plain YAML, and Argo CD applies and tracks it like any other folder. There is no Helm release, and `helm list` or `helm upgrade` have nothing to work on. The Application is the release.

</details>

## Cleanup

The next exercise generates the Applications instead. Remove this one first.

**(host)**

```bash
git rm control/apps/store.yaml
git commit -m "Remove the store Application"
git push
```

**(VM)** Wait until the namespace is gone (`NotFound`). Keep the project and the chart:

```bash
argocd app get root --refresh > /dev/null
sleep 30
kubectl get namespace store
```
