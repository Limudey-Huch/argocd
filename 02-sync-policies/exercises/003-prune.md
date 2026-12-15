# Exercise 003 — Prune

**Chapter:** 02 Sync Policies | **Time:** ~10 min

## Goal

Remove an object from Git and see that Argo CD does not delete it from the cluster — until prune is on.

**Needs:** the `web` app from exercise 002 (automatic sync and self-heal on, prune off).

## Tasks

**1. (host)** Remove the Service from Git:

```bash
cd <mount-point>/argocd-lab
git rm workloads/web/service.yaml
git commit -m "Remove the web Service"
git push
```

**2. (VM)** Refresh, then look at the app, at the Service, and at what the controller decided:

```bash
argocd app get web --refresh > /dev/null
sleep 5
kubectl get application web -n argocd
kubectl get service web -n web
argocd app get web | grep -E 'Sync Status|Service'
kubectl logs -n argocd argocd-application-controller-0 --since=2m | grep -o 'Skipping auto-sync[^"]*' | sort -u
```

**3. (VM)** Turn on prune. The policy change alone does not start a sync, so refresh too:

```bash
cd ~/labs/02
sed -i 's/prune: false/prune: true/' web-app.yaml
kubectl apply -f web-app.yaml
argocd app get web --refresh > /dev/null
sleep 8
kubectl get application web -n argocd
kubectl get service web -n web
```

## Questions

1. After task 2, was the Service still there? What was the sync status of the app, and of the Service?
2. What did the controller write in its log?
3. Self-heal was on. Why did it not delete the Service?
4. Why is prune off by default?

<details>
<summary>Solution</summary>

1. Yes, the Service was still there. The app was `OutOfSync`, and so was the Service — it is live but no longer in Git. The Deployment and Namespace stayed `Synced`.
2. `Skipping auto-sync: need to prune extra resources only but automated prune is disabled`. Argo CD saw the difference and decided, on purpose, not to act.
3. Self-heal makes the cluster match Git for objects that are **in** Git. Deleting an object is a separate decision, controlled only by `prune`.
4. Deleting is the dangerous direction. A wrong `path`, a moved file or a bad merge would otherwise delete live objects — maybe a database. With prune off, a removal from Git is only reported. With prune on, removing the file **is** the delete. After task 3 the app was `Synced` and the Service was gone.

</details>

## Cleanup

None. Keep the app for the next exercise.
