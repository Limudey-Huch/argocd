# Exercise 003 — Healthy, but Broken

**Chapter:** 06 Sync Waves and Hooks | **Time:** ~15 min

## Goal

Push a change that leaves every object `Healthy` but breaks the app. Only the smoke test notices. Then fix it with `git revert`.

**Needs:** `orders` with the smoke test from exercise 002.

## Tasks

**1. (host)** A mistake: the `api` Service sends traffic to port 8080, but nginx listens on 80:

```bash
cd <mount-point>/argocd-lab
perl -pi -e 's/^(\s+)- port: 80$/$1- port: 80\n$1  targetPort: 8080/' workloads/orders/api.yaml
git diff
```

`git diff` shows one new line, `targetPort: 8080`, under the `api` Service port. Then:

```bash
git commit -am "api Service: targetPort 8080"
git push
```

**2. (VM)** Refresh, wait a minute, and look at the app, the last operation and the Jobs:

```bash
argocd app get orders --refresh > /dev/null
sleep 60
kubectl get application orders -n argocd
kubectl get application orders -n argocd -o jsonpath='{.status.operationState.phase}: {.status.operationState.message}{"\n"}'
kubectl get jobs -n orders
JOB=$(kubectl get jobs -n orders --sort-by=.metadata.creationTimestamp -o name | tail -1)
kubectl logs -n orders $JOB
```

**3. (host)** Fix it where it was made:

```bash
git revert --no-edit HEAD
git push
```

**4. (VM)** The failed sync is still being retried. Look, stop it, and let auto-sync take the fix:

```bash
argocd app get orders --refresh > /dev/null
sleep 10
kubectl get application orders -n argocd
argocd app terminate-op orders
sleep 60
kubectl get application orders -n argocd -o jsonpath='{.status.sync.status} {.status.health.status} | {.status.operationState.phase}: {.status.operationState.message}{"\n"}'
kubectl get jobs -n orders
```

## Questions

1. In task 2, were the app's sync and health good? What did the operation say?
2. What did the smoke test's log show? Why did no health check catch this?
3. In task 4, before `terminate-op`, was the revert applied? Why not?
4. Which Jobs are left at the end, and why?

<details>
<summary>Solution</summary>

1. `Synced` and `Healthy`. The operation: `Running: one or more synchronization tasks completed unsuccessfully. Retrying attempt #2 …`. Auto-sync retries a failed sync — up to 5 times, with growing pauses — and then stops at `Failed: … (retried 5 times)`.
2. `wget: can't connect to remote host (10.x.x.x): Connection refused`. The `api` Pod runs and is ready, so the Deployment is `Healthy`, and a Service is healthy as soon as it exists. Every object is fine; only the path through them is broken. A test from the outside is the only thing that sees it.
3. No: the app was `OutOfSync` — Git has the fix, the cluster still has port 8080. One operation runs at a time, and the retries of the failed one block the next. Without `terminate-op` the fix waits until the retries end (about 5 minutes).
4. The failed smoke tests stay (one per failed revision), because `HookSucceeded` deletes only Jobs that pass. The passing one after the revert was deleted. The operation ends `Succeeded: successfully synced (no more tasks)`, and the app is `Synced` `Healthy` with the Service back on port 80.

</details>

## Cleanup

Remove `orders` in the safe order (chapter 04): the Application first, the project in a second commit.

**(host)**

```bash
cd <mount-point>/argocd-lab
git rm control/apps/orders.yaml
git commit -m "Remove the orders Application"
git push
```

**(VM)**

```bash
argocd app get root --refresh > /dev/null
sleep 30
kubectl get applications -n argocd
kubectl get namespace orders
```

**(host)** When the namespace is gone (`NotFound`):

```bash
git rm control/projects/orders-team.yaml
git commit -m "Remove the orders-team project"
git push
```

Keep `workloads/orders` in the repository.
