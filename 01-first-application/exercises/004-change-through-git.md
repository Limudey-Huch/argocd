# Exercise 004 — Change Through Git

**Chapter:** 01 Your First Application | **Time:** ~10 min

## Goal

Change the app the GitOps way: a commit, not a `kubectl` command. See how Argo CD notices the commit and what a sync records.

**Needs:** the `web` app from exercise 003.

## Tasks

**1. (host)** Scale to 3 in Git:

```bash
cd <mount-point>/argocd-lab
sed -i.bak 's/replicas: 2/replicas: 3/' workloads/web/deployment.yaml && rm workloads/web/deployment.yaml.bak
git commit -am "Scale web to 3"
git push
```

**2. (VM)** Argo CD checks Git every few minutes. Don't wait: `--refresh` makes it read Git now:

```bash
kubectl get application web -n argocd
argocd app get web --refresh | grep -E 'Sync Status|Health Status'
argocd app diff web
```

**3. (VM)** Sync and look at the history:

```bash
argocd app sync web > /dev/null
kubectl get deployment web -n web
argocd app history web
```

**4. (host)** Compare the history with Git:

```bash
git log --oneline -3
```

## Questions

1. Right after the push, was the Application still `Synced`? Why?
2. What did `argocd app diff` show?
3. What does each line of `argocd app history` record? Compare the revisions with `git log`.

<details>
<summary>Solution</summary>

1. Usually yes. Argo CD reads Git on a timer (about every 3 minutes), so for a short time it does not know about the commit. After `--refresh` it read Git at once and showed `OutOfSync`, while the health stayed `Healthy`: the app works, it just does not match Git.
2. One field: `replicas`, `2` in the cluster and `3` in Git.
3. One line per sync: an ID, the time, and the branch with the **Git commit** that was deployed, e.g. `main (06d54c8)`. The short hashes are the same as in `git log --oneline`. The cluster's history is the Git history.

</details>

## Cleanup

None. Keep the app for the next exercise.
