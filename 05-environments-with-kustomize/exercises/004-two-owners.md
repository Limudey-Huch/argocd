# Exercise 004 — Two Owners

**Chapter:** 05 Environments with Kustomize | **Time:** ~15 min

## Goal

Add a second Application that deploys the same overlay to the same namespace, and see how Argo CD reports two owners for one object.

**Needs:** `shop-dev` from exercise 003.

## Tasks

**1. (VM)** Note who owns the `shop` Deployment in `shop-dev` now. Argo CD writes it in an annotation:

```bash
kubectl get deploy shop -n shop-dev -o jsonpath='{.metadata.annotations.argocd\.argoproj\.io/tracking-id}{"\n"}'
```

**2. (host)** A mistake: a copy of `shop-dev` with another name. Same path, same destination:

```bash
cd <mount-point>/argocd-lab
sed 's/name: shop-dev/name: shop-dev-copy/' control/apps/shop-dev.yaml > control/apps/shop-dev-copy.yaml
grep -E 'name:|path:|namespace:' control/apps/shop-dev-copy.yaml
git add control/apps/shop-dev-copy.yaml
git commit -m "Add shop-dev-copy"
git push
```

**3. (VM)** Refresh `root`, then look at both Applications and the annotation:

```bash
argocd app get root --refresh > /dev/null
sleep 25
kubectl get application shop-dev shop-dev-copy -n argocd
kubectl get application shop-dev shop-dev-copy -n argocd -o jsonpath='{range .items[*]}{.metadata.name}: {.status.conditions[*].message}{"\n"}{end}'
kubectl get deploy shop -n shop-dev -o jsonpath='{.metadata.annotations.argocd\.argoproj\.io/tracking-id}{"\n"}'
```

**4. (host)** Fix it where it was made — in Git:

```bash
git rm control/apps/shop-dev-copy.yaml
git commit -m "Remove shop-dev-copy"
git push
```

**5. (VM)** Refresh, and check that `shop-dev` still has its objects:

```bash
argocd app get root --refresh > /dev/null
sleep 25
kubectl get applications -n argocd
argocd app get shop-dev --refresh > /dev/null
sleep 10
kubectl get application shop-dev -n argocd
kubectl get deploy,svc -n shop-dev
kubectl get deploy shop -n shop-dev -o jsonpath='{.metadata.annotations.argocd\.argoproj\.io/tracking-id}{"\n"}'
```

## Questions

1. Who owned the Deployment in task 1? And in task 3?
2. What did the two Applications report? Were they `Synced`?
3. Why is this dangerous, even when everything looks `Synced`?
4. Why did deleting `shop-dev-copy` not delete the `shop` Deployment, even though it has a finalizer?

<details>
<summary>Solution</summary>

1. Both times `shop-dev:apps/Deployment:shop-dev/shop` — the Application name comes first. The first owner kept the annotation.
2. `shop-dev` stayed `Synced`, with no condition. `shop-dev-copy` was `OutOfSync`, with `SharedResourceWarning`: `Deployment/shop is part of applications argocd/shop-dev-copy and shop-dev` — and the same for the Service and the Namespace. Its sync "succeeded", but it stays `OutOfSync`, because the objects are tracked by the other Application.
3. Two reconcilers, one object. A change to one Application (a new path, a removal, `prune`) can change or delete objects the other one relies on. Only one of them shows a warning — someone looking at `shop-dev` sees a healthy, `Synced` app and no hint of the problem.
4. A finalizer deletes only the objects its Application **tracks** — the ones whose tracking annotation names it. The annotation named `shop-dev`, so the copy's finalizer deleted nothing, and the Deployment kept its age. Fix ownership in Git, and review that no two Applications use the same path and destination.

</details>

## Cleanup

Remove the shop environments in the safe order (chapter 04): Applications first, the project in a second commit.

**(host)**

```bash
cd <mount-point>/argocd-lab
git rm control/apps/shop-dev.yaml control/apps/shop-staging.yaml
git commit -m "Remove the shop Applications"
git push
```

**(VM)**

```bash
argocd app get root --refresh > /dev/null
sleep 30
kubectl get applications -n argocd
kubectl get namespace shop-dev shop-staging
```

**(host)** When both namespaces are gone (`NotFound`):

```bash
git rm control/projects/shop-team.yaml
git commit -m "Remove the shop-team project"
git push
```

Keep `workloads/shop` in the repository — chapter 07 uses the same idea with Helm.
