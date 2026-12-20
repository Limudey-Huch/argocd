# Exercise 002 — One Application per Environment

**Chapter:** 05 Environments with Kustomize | **Time:** ~15 min

## Goal

Deploy each overlay with its own Application, inside a project for the shop team. Argo CD runs Kustomize for you.

**Needs:** the `shop` base and overlays from exercise 001, and `root` from chapter 03.

## Tasks

**1. (host)** A project for the shop team — both environments, nothing else:

```bash
cd <mount-point>/argocd-lab
cat > control/projects/shop-team.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: shop-team
  namespace: argocd
spec:
  description: Apps of the shop team
  sourceRepos:
    - $(git remote get-url origin)
  destinations:
    - server: https://kubernetes.default.svc
      namespace: shop-dev
    - server: https://kubernetes.default.svc
      namespace: shop-staging
  clusterResourceWhitelist:
    - group: ""
      kind: Namespace
EOF
```

**2. (host)** One Application per environment. They differ only in name, overlay and namespace:

```bash
for ENV in dev staging; do
cat > control/apps/shop-$ENV.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: shop-$ENV
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: shop-team
  source:
    repoURL: $(git remote get-url origin)
    targetRevision: main
    path: workloads/shop/overlays/$ENV
  destination:
    server: https://kubernetes.default.svc
    namespace: shop-$ENV
  syncPolicy:
    automated:
      enabled: true
      selfHeal: true
      prune: true
EOF
done
git add control
git commit -m "Add shop-team and the shop-dev and shop-staging Applications"
git push
```

There is nothing about Kustomize in the Application. Argo CD sees `kustomization.yaml` in the folder and renders it.

**3. (VM)** Refresh `root`, and look right away:

```bash
argocd app get root --refresh > /dev/null
sleep 10
kubectl get applications -n argocd
kubectl get application shop-dev -n argocd -o jsonpath='{.status.conditions[*].message}{"\n"}'
```

**4. (VM)** Wait until both environments are healthy (up to 3 minutes), then compare them:

```bash
argocd app wait shop-dev shop-staging --health --timeout 180 > /dev/null
kubectl get applications -n argocd
kubectl get deploy shop -n shop-dev -o jsonpath='{.spec.replicas} {.spec.template.spec.containers[0].image}{"\n"}'
kubectl get deploy shop -n shop-staging -o jsonpath='{.spec.replicas} {.spec.template.spec.containers[0].image}{"\n"}'
kubectl get application shop-dev web -n argocd -o custom-columns=NAME:.metadata.name,SOURCE-TYPE:.status.sourceType
```

## Questions

1. Right after the refresh, what did the new Applications show? Why?
2. After the wait, which Applications exist, and are they all healthy?
3. What are the replicas and the image in each environment?
4. What source type did Argo CD detect for `shop-dev` and for `web`? How?

<details>
<summary>Solution</summary>

1. Usually `Unknown` with `Application referencing project shop-team which does not exist`. `root` creates the project and the Applications in the same sync, and an Application can be checked before its project exists. A minute or two later the controller checks again and the app syncs. Chapter 06 fixes the order with sync waves.
2. `root`, `web`, `shop-dev` and `shop-staging`, all `Synced` and `Healthy`.
3. dev: `1 nginx:1.27`. staging: `2 nginx:1.27`. The same base, two renders.
4. `shop-dev`: `Kustomize`. `web`: `Directory`. The repo-server found a `kustomization.yaml` in the path of `shop-dev` and ran Kustomize. A folder without one is plain YAML.

</details>

## Cleanup

None. The next exercises use both environments.
