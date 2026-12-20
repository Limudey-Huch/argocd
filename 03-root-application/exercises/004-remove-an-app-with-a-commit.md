# Exercise 004 — Remove an App with a Commit

**Chapter:** 03 The Root Application | **Time:** ~10 min

## Goal

Remove the `hello` app by deleting files in Git, and follow the chain of deletes it causes.

**Needs:** `root`, `web` and `hello` from exercise 003.

## Tasks

**1. (host)** Remove `hello` from Git — its Application and its workload:

```bash
cd <mount-point>/argocd-lab
git rm -r control/apps/hello.yaml workloads/hello
git commit -m "Remove the hello app"
git push
```

**2. (VM)** Refresh `root`, and follow the deletes:

```bash
argocd app get root --refresh > /dev/null
sleep 20
kubectl get applications -n argocd
kubectl get namespace hello
```

## Questions

1. Which object was deleted first, and which deletes followed it?
2. Which setting allowed `root` to delete the `hello` Application?
3. What would have happened if `hello` had no finalizer?

<details>
<summary>Solution</summary>

1. The chain:

```text
git rm control/apps/hello.yaml
        │
        ▼
root (prune: true)  ── deletes ──►  Application hello
        │
        ▼
hello's finalizer   ── deletes ──►  Namespace hello, Deployment hello
        │
        ▼
Kubernetes          ── deletes ──►  ReplicaSet, Pods (ownerReferences)
```

2. `prune: true` on `root`. With `prune: false`, `root` would have shown `OutOfSync` and left the Application in place (chapter 02).
3. `root` would delete the `hello` Application, but its Namespace and Deployment would stay in the cluster, no longer managed by anyone — orphans. That is why every Application in `control/apps/` has the finalizer.

</details>

## Cleanup

None.
