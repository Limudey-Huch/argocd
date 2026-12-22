# Exercise 003 — Add an Environment

**Chapter:** 07 Helm and ApplicationSets | **Time:** ~10 min

## Goal

Add `qa` with a commit. Forget the required value first, and find where the failure is.

**Needs:** the `store` ApplicationSet from exercise 002.

## Tasks

**1. (host)** A new folder — but without `region`:

```bash
cd <mount-point>/argocd-lab
mkdir -p workloads/store/environments/qa
cat > workloads/store/environments/qa/values.yaml <<'EOF'
replicaCount: 1
EOF
git add workloads/store/environments/qa
git commit -m "Add qa"
git push
```

**2. (VM)** Ask the ApplicationSet to read Git now (otherwise it can take a few minutes), then look:

```bash
kubectl annotate applicationset store -n argocd argocd.argoproj.io/application-set-refresh=true --overwrite
sleep 15
kubectl get applications -n argocd
kubectl get application store-qa -n argocd -o jsonpath='{.status.conditions[0].message}' | grep -o 'Error: .*'
kubectl get namespace store-qa
```

**3. (host)** Fix it in Git:

```bash
cat > workloads/store/environments/qa/values.yaml <<'EOF'
region: eu-qa
replicaCount: 1
EOF
git commit -am "qa: set region"
git push
```

**4. (VM)** Refresh `store-qa` and check it:

```bash
argocd app get store-qa --refresh > /dev/null
argocd app wait store-qa --health --timeout 120 > /dev/null
kubectl get application store-qa -n argocd
kubectl get cm store-config -n store-qa -o jsonpath='{.data.REGION}{"\n"}'
```

## Questions

1. Was `store-qa` generated, even though its values are wrong?
2. What did it report, and which layer failed: the ApplicationSet, Helm, or Kubernetes?
3. Did any object reach the cluster?
4. What did the annotation in task 2 do?

<details>
<summary>Solution</summary>

1. Yes. The generator only needs a folder; it does not read the values.
2. `store-qa` was `Unknown`, with `ComparisonError … Error: execution error at (store/templates/configmap.yaml:7:13): region is required`. The ApplicationSet worked. Helm failed to render — before Kubernetes saw any YAML.
3. No: `namespaces "store-qa" not found`. A render failure applies nothing, so it cannot break a running environment.
4. It tells the ApplicationSet controller to read Git now, like `--refresh` for an Application. The controller removes the annotation when it is done. Without it, a new folder can take a few minutes to appear, because the repo-server caches what it read.

After the fix: `store-qa` `Synced` `Healthy`, `REGION` is `eu-qa`.

</details>

## Cleanup

None. Exercise 004 removes `qa`.
