# Exercise 003 — A Destination the Project Denies

**Chapter:** 04 AppProjects | **Time:** ~10 min

## Goal

Point `web` at a namespace its project does not allow, and see where the error shows up.

**Needs:** `web` in the `web-team` project from exercise 002.

## Tasks

**1. (host)** Change the destination of `web` to `default`:

```bash
cd <mount-point>/argocd-lab
sed -i.bak 's/    namespace: web/    namespace: default/' control/apps/web.yaml && rm control/apps/web.yaml.bak
grep -A2 destination: control/apps/web.yaml
git commit -am "Deploy web to default"
git push
```

**2. (VM)** Refresh `root` and look at `web`:

```bash
argocd app get root --refresh > /dev/null
sleep 15
kubectl get application web -n argocd
kubectl get application web -n argocd -o jsonpath='{range .status.conditions[*]}{.type}: {.message}{"\n"}{end}'
kubectl get deploy -n web
```

**3. (host)** Undo it with a new commit:

```bash
git revert --no-edit HEAD
git push
```

**4. (VM)** Refresh `root` (it puts the destination back), then `web` (it checks itself again), and look:

```bash
argocd app get root --refresh > /dev/null
sleep 10
kubectl get application web -n argocd -o jsonpath='{.spec.destination.namespace}{"\n"}'
argocd app get web --refresh > /dev/null
sleep 5
kubectl get application web -n argocd
```

## Questions

1. Did the API server accept the changed Application? Did `root` apply it?
2. What did the `web` Application report? Was it a Pod error?
3. Was anything deleted from namespace `web`?

<details>
<summary>Solution</summary>

1. Yes, both. The Application is a valid object, so `root` applied it from Git. The project is checked later, by the `web` Application's controller.
2. Sync and health status `Unknown`, and a condition `InvalidSpecError: application destination server 'https://kubernetes.default.svc' and namespace 'default' do not match any of the allowed destinations in project 'web-team'`. Not a Pod error — Argo CD refused to deploy anything at all. The guardrail worked.
3. No. The app could not be compared or synced, so nothing changed; the Deployment kept running. After the revert, `root` put back `namespace: web` within seconds, but `web` kept showing the old error until its own refresh — then `Synced` and `Healthy`. Two layers, two refreshes.

</details>

## Cleanup

None — the revert in task 3 was the cleanup.
