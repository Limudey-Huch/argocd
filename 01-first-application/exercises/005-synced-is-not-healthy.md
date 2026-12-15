# Exercise 005 — Synced Is Not Healthy

**Chapter:** 01 Your First Application | **Time:** ~10 min

## Goal

Push a broken image tag and see an app that is `Synced` but not `Healthy`. Then fix it in Git.

**Needs:** the `web` app from exercise 004.

## Tasks

**1. (host)** Push a tag that does not exist:

```bash
cd <mount-point>/argocd-lab
sed -i.bak 's/nginx:1.27/nginx:1.27-broken/' workloads/web/deployment.yaml && rm workloads/web/deployment.yaml.bak
git commit -am "Use a broken image tag"
git push
```

**2. (VM)** Sync. `sync` reads the newest commit of `main` itself, so no refresh is needed. `--async` returns at once without printing the result:

```bash
argocd app sync web --async > /dev/null
sleep 20
kubectl get application web -n argocd
kubectl get pods -n web
```

**3. (host)** Fix it with a new commit that undoes the last one:

```bash
git revert --no-edit HEAD
git push
```

**4. (VM)** Sync again, wait for health, and look at the history:

```bash
argocd app sync web > /dev/null
argocd app wait web --health --timeout 120 > /dev/null
kubectl get application web -n argocd
kubectl get pods -n web
argocd app history web
```

## Questions

1. After task 2, what were the `SYNC STATUS` and the `HEALTH STATUS`?
2. Why is the app `Synced` even though it does not work?
3. Why are some old Pods still running?
4. Why did we fix it with `git revert` and not with `kubectl set image`?
5. How many lines does the history have now, and which one is the fix?

<details>
<summary>Solution</summary>

1. `Synced` and `Progressing`. One new Pod is in `ImagePullBackOff`. After the Deployment's `progressDeadlineSeconds` (10 minutes by default) the health becomes `Degraded`.
2. **Sync** compares the cluster with Git, and the cluster now has exactly what Git says: `nginx:1.27-broken`. **Health** asks whether the objects work. Argo CD deployed the wrong thing correctly. Git was wrong, not Argo CD.
3. The rolling update (chapter 12 of the Kubernetes course): the new Pods are not ready (`ImagePullBackOff`), so the Deployment keeps old Pods running.
4. Git is the desired state. A `kubectl` fix would make the cluster differ from Git — Argo CD would show `OutOfSync`, and the next sync would bring the broken tag back. `git revert` is a new commit, so the history keeps both the mistake and the fix.
5. Four: the first app, the scale to 3, the broken tag, and the revert. The fix is a **new** line with a new commit (`Revert "Use a broken image tag"`) — not a jump back to an old line.

</details>

## Cleanup

Delete the Application. Because of its finalizer, Argo CD deletes the app's objects, including the namespace:

```bash
cd ~/labs/01
kubectl delete -f web-app.yaml
kubectl get namespace web
```

Keep `workloads/web` in the repository and keep `repo-secret.yaml` — chapter 02 uses them.
