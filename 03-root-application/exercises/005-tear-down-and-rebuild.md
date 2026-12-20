# Exercise 005 — Tear Down and Rebuild

**Chapter:** 03 The Root Application | **Time:** ~10 min

## Goal

Delete `root` and watch everything under it disappear. Then rebuild everything from Git with one command.

**Needs:** `root` and `web` from exercise 004, and the read-only clone in `~/labs/03/repo`.

## Tasks

**1. (VM)** Note what runs now, then delete `root`. The delete waits for the whole chain of finalizers — about a minute:

```bash
cd ~/labs/03
kubectl get applications -n argocd
kubectl get deploy -n web
kubectl delete -f repo/bootstrap/root.yaml
kubectl get applications -n argocd
kubectl get namespace web
```

**2. (VM)** Rebuild. Pull first, so you apply the newest version of the file in Git:

```bash
git -C repo pull --quiet
kubectl apply -f repo/bootstrap/root.yaml
sleep 30
kubectl get applications -n argocd
kubectl get deploy -n web
```

## Questions

1. After task 1, what was left: Applications, namespace `web`?
2. What did you need to rebuild everything? Where did the rest come from?
3. The cluster is lost. What do you need to get the same apps on a new cluster?

<details>
<summary>Solution</summary>

1. Nothing. `root`'s finalizer deleted the `web` Application; `web`'s finalizer deleted namespace `web` and everything in it. One delete at the top removes the whole tree.
2. One file: `bootstrap/root.yaml`. Everything else — the `web` Application, its Deployment and Service, the replica count — came from Git. `web` came back with 4 replicas, as written in Git in chapter 02.
3. Argo CD installed, the repository Secret, and one `kubectl apply` of `bootstrap/root.yaml`. The repository is the whole description of the apps; the cluster can be rebuilt from it.

</details>

## Cleanup

None. Keep `root` and `web` running — chapter 04 adds to `control/`.

> From chapter 04 on, `control/` also holds an AppProject. Then deleting `root` like this gets stuck — see "Delete Applications before their project" in [chapter 04](../../04-appprojects/04-appprojects.md).
