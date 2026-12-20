# Exercise 003 — Promote a Version

**Chapter:** 05 Environments with Kustomize | **Time:** ~10 min

## Goal

Release `nginx:1.28` to dev first, check it, then promote it to staging — two one-line commits.

**Needs:** `shop-dev` and `shop-staging` from exercise 002.

## Tasks

**1. (host)** Release to dev only:

```bash
cd <mount-point>/argocd-lab
sed -i.bak 's/newTag: "1.27"/newTag: "1.28"/' workloads/shop/overlays/dev/kustomization.yaml && rm workloads/shop/overlays/dev/kustomization.yaml.bak
git commit -am "shop dev: nginx 1.28"
git push
```

**2. (VM)** Refresh both, and compare:

```bash
argocd app get shop-dev --refresh > /dev/null
argocd app get shop-staging --refresh > /dev/null
sleep 20
kubectl get deploy shop -n shop-dev -o jsonpath='{.spec.replicas} {.spec.template.spec.containers[0].image}{"\n"}'
kubectl get deploy shop -n shop-staging -o jsonpath='{.spec.replicas} {.spec.template.spec.containers[0].image}{"\n"}'
```

**3. (host)** dev works. Promote the same version to staging:

```bash
sed -i.bak 's/newTag: "1.27"/newTag: "1.28"/' workloads/shop/overlays/staging/kustomization.yaml && rm workloads/shop/overlays/staging/kustomization.yaml.bak
git diff
git commit -am "shop staging: promote nginx 1.28"
git push
```

**4. (VM)** Refresh staging and compare again:

```bash
argocd app get shop-staging --refresh > /dev/null
sleep 20
kubectl get deploy shop -n shop-dev -o jsonpath='{.spec.replicas} {.spec.template.spec.containers[0].image}{"\n"}'
kubectl get deploy shop -n shop-staging -o jsonpath='{.spec.replicas} {.spec.template.spec.containers[0].image}{"\n"}'
```

## Questions

1. After task 2, which environment ran which image?
2. What did the promotion commit change? Did it touch the replicas?
3. Why promote with a commit and not with `kubectl set image` in `shop-staging`?
4. How do you see later when staging got 1.28?

<details>
<summary>Solution</summary>

1. dev: `1 nginx:1.28`. staging: `2 nginx:1.27`. One overlay changed; the other Application had nothing new to deploy.
2. One line in `overlays/staging/kustomization.yaml`: `newTag: "1.27"` → `"1.28"`. Replicas stayed 1 in dev and 2 in staging — promotion moves the version, not the environment's own settings.
3. Self-heal would undo it in seconds, and Git would still say 1.27. The commit is the release: reviewed, with history, and the same for every environment.
4. `git log workloads/shop/overlays/staging`, or `argocd app history shop-staging` — the commit `shop staging: promote nginx 1.28`.

</details>

## Cleanup

None.
