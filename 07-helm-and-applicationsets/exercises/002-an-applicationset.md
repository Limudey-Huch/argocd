# Exercise 002 — An ApplicationSet

**Chapter:** 07 Helm and ApplicationSets | **Time:** ~15 min

## Goal

Let an ApplicationSet create one Application per folder in `environments/`. Each environment is a values file with only what differs.

**Needs:** the `store` chart and the `store-team` project from exercise 001.

## Tasks

**1. (host)** Two environments. Each folder holds only its differences:

```bash
cd <mount-point>/argocd-lab
mkdir -p workloads/store/environments/dev workloads/store/environments/prod
cat > workloads/store/environments/dev/values.yaml <<'EOF'
region: eu-dev
EOF
cat > workloads/store/environments/prod/values.yaml <<'EOF'
region: eu-prod
replicaCount: 2
EOF
```

**2. (host)** The ApplicationSet — a template for an Application, filled in once per folder:

```bash
mkdir -p control/applicationsets
cat > control/applicationsets/store.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: store
  namespace: argocd
spec:
  goTemplate: true
  goTemplateOptions: ["missingkey=error"]
  generators:
    - git:
        repoURL: $(git remote get-url origin)
        revision: main
        requeueAfterSeconds: 30
        directories:
          - path: workloads/store/environments/*
  template:
    metadata:
      name: 'store-{{.path.basename}}'
      finalizers:
        - resources-finalizer.argocd.argoproj.io
    spec:
      project: store-team
      source:
        repoURL: $(git remote get-url origin)
        targetRevision: main
        path: workloads/store/chart
        helm:
          valueFiles:
            - values.yaml
            - '../environments/{{.path.basename}}/values.yaml'
      destination:
        server: https://kubernetes.default.svc
        namespace: 'store-{{.path.basename}}'
      syncPolicy:
        automated:
          enabled: true
          selfHeal: true
          prune: true
EOF
git add control/applicationsets workloads/store/environments
git commit -m "Add the store ApplicationSet with dev and prod"
git push
```

| Field | Meaning |
|---|---|
| `generators.git.directories.path` | One result per folder that matches `environments/*` |
| `{{.path.basename}}` | The folder's last name: `dev`, `prod` |
| `requeueAfterSeconds: 30` | Read Git again every 30 seconds |
| `goTemplate`, `missingkey=error` | Use Go templates; a misspelled parameter is an error, not an empty string |
| `template` | An Application, with `{{…}}` filled in per folder |
| `helm.valueFiles` | `values.yaml` first, then the environment's file on top. Paths are relative to the chart |

**3. (VM)** Refresh `root`, wait for the generated Applications, and compare them:

```bash
argocd app get root --refresh > /dev/null
sleep 20
argocd app wait store-dev store-prod --health --timeout 180 > /dev/null
kubectl get applicationset -n argocd
kubectl get applications -n argocd
for E in dev prod; do echo "$E: $(kubectl get deploy store -n store-$E -o jsonpath='{.spec.replicas}') $(kubectl get cm store-config -n store-$E -o jsonpath='{.data.REGION}')"; done
```

**4. (VM)** Who owns the generated Applications?

```bash
kubectl get application store-dev -n argocd -o jsonpath='{.metadata.ownerReferences[0].kind}/{.metadata.ownerReferences[0].name}{"\n"}'
kubectl get application store-dev -n argocd -o jsonpath='{.metadata.finalizers}{"\n"}'
```

## Questions

1. Which Applications were generated, and why those names?
2. What are the replicas and region of each environment? Where did each value come from?
3. Who owns `store-dev`? Is there a file for it anywhere in Git?
4. How would you add a third environment?

<details>
<summary>Solution</summary>

1. `store-dev` and `store-prod` — one per folder in `environments/`, named from `store-{{.path.basename}}`. All `Synced` and `Healthy`.
2. `dev: 1 eu-dev` and `prod: 2 eu-prod`. `replicaCount: 1` and the image come from the chart's `values.yaml`; `region` (and prod's `replicaCount: 2`) from the environment's file, which is applied on top.
3. `ApplicationSet/store` — a Kubernetes `ownerReference`. There is no file for it: the Application is generated from the ApplicationSet, the chart and the folder. It has the finalizer from the template, so deleting it deletes what it deployed (exercise 004).
4. Add a folder with a `values.yaml` under `environments/`, and push. Exercise 003.

</details>

## Cleanup

None. The next exercises use the ApplicationSet.
