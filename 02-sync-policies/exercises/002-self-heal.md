# Exercise 002 — Self-Heal

**Chapter:** 02 Sync Policies | **Time:** ~10 min

## Goal

Turn on self-heal and see Argo CD undo live changes — the drift from exercise 001, a new live edit, and even a deleted Deployment.

**Needs:** the `web` app from exercise 001, still with 1 live replica (`OutOfSync`).

## Tasks

**1. (VM)** Turn on self-heal and watch the drift from exercise 001 disappear:

```bash
cd ~/labs/02
sed -i 's/selfHeal: false/selfHeal: true/' web-app.yaml
kubectl apply -f web-app.yaml
sleep 10
kubectl get application web -n argocd
kubectl get deployment web -n web
```

**2. (VM)** Another live edit. Copy the whole block at once — the repair takes only a few seconds:

```bash
kubectl scale deployment web -n web --replicas=8
kubectl get deployment web -n web -o jsonpath='{.spec.replicas}{"\n"}'
sleep 10
kubectl get deployment web -n web -o jsonpath='{.spec.replicas}{"\n"}'
```

**3. (VM)** Delete the whole Deployment:

```bash
kubectl delete deployment web -n web
sleep 10
kubectl get deployment web -n web
argocd app history web
```

## Questions

1. What happened in task 1 as soon as self-heal was on?
2. In task 2, what were the two `replicas` values?
3. Did the Deployment come back in task 3? Did the history get a new line?
4. Self-heal is on. What is now the only way to change the number of replicas?

<details>
<summary>Solution</summary>

1. Argo CD synced at once: back to 4 replicas and `Synced`. Self-heal applies to drift that already exists, not only to new edits.
2. `8`, then `4`. The API accepted the edit, and a few seconds later Argo CD put Git's value back.
3. Yes — Argo CD created it again from Git, with new Pods. Usually no new line: self-heal re-applies the commit that is already deployed, so history (one line per deployed commit) does not change.
4. A commit in Git. Any live change is undone within seconds — even in an emergency. That is the point of self-heal, and also its cost: emergency fixes must go through Git too.

</details>

## Cleanup

None. Keep the app for the next exercise.
