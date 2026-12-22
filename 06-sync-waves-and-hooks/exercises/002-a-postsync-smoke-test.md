# Exercise 002 — A PostSync Smoke Test

**Chapter:** 06 Sync Waves and Hooks | **Time:** ~10 min

## Goal

Add a Job that runs after every sync and checks that `api` answers. See that adding a hook alone does not start a sync.

**Needs:** `orders` from exercise 001.

## Tasks

**1. (host)** The smoke test: a Job that asks `api` for its page:

```bash
cd <mount-point>/argocd-lab
cat > workloads/orders/smoke-test.yaml <<'EOF'
apiVersion: batch/v1
kind: Job
metadata:
  generateName: smoke-test-
  namespace: orders
  annotations:
    argocd.argoproj.io/hook: PostSync
    argocd.argoproj.io/hook-delete-policy: HookSucceeded
spec:
  backoffLimit: 0
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: check
          image: busybox:1.36
          command: ["sh", "-c", "wget -q -T 5 -O - http://api | grep -i '<title>'"]
EOF
git add workloads/orders/smoke-test.yaml
git commit -m "Add a PostSync smoke test"
git push
```

| Field | Meaning |
|---|---|
| `argocd.argoproj.io/hook: PostSync` | Not a normal object: run it after every successful sync, once all objects are healthy |
| `generateName: smoke-test-` | A new name for every run, so runs never collide |
| `hook-delete-policy: HookSucceeded` | Delete the Job when it passes. A failed Job stays, so you can read its logs |
| `backoffLimit: 0` | One try. A failed check fails the sync at once |

**2. (VM)** Refresh `orders`. Is it `OutOfSync`? Did a Job run?

```bash
argocd app get orders --refresh > /dev/null
sleep 10
kubectl get application orders -n argocd
kubectl get jobs -n orders
```

**3. (VM)** Hooks run as part of a sync. Start one, and look at the last lines:

```bash
argocd app sync orders --timeout 120 | tail -8
kubectl get jobs -n orders
```

## Questions

1. After the commit, was `orders` `OutOfSync`? Did a Job run? Why?
2. What did the sync report for the hook?
3. Where is the Job now?

<details>
<summary>Solution</summary>

1. No: still `Synced`, and `No resources found`. A hook is not part of the desired state — Argo CD does not compare it with the cluster, so adding one does not change the sync status, and auto-sync has nothing to do. The hook runs at the next sync: a manual one, or the next commit that changes a real object.
2. A row like `batch  Job  orders  smoke-test-…-postsync-…  Succeeded  Synced  PostSync  Reached expected number of succeeded pods`. The name is `smoke-test-` plus the commit and a time stamp.
3. Gone: `HookSucceeded` deleted it when it passed.

</details>

## Cleanup

None. Exercise 003 uses the smoke test.
