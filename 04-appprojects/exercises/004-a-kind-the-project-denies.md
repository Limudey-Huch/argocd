# Exercise 004 — A Kind the Project Denies

**Chapter:** 04 AppProjects | **Time:** ~10 min

## Goal

Add a cluster-scoped object that the project does not allow — a ClusterRole — and see the sync refuse that one object.

**Needs:** `web` in the `web-team` project.

## Tasks

**1. (host)** Add a ClusterRole to the `web` workload:

```bash
cd <mount-point>/argocd-lab
cat > workloads/web/clusterrole.yaml <<'EOF'
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: web-reader
rules:
  - apiGroups: [""]
    resources: ["pods"]
    verbs: ["get", "list"]
EOF
git add workloads/web/clusterrole.yaml
git commit -m "Add a ClusterRole to web"
git push
```

**2. (VM)** Refresh `web` and look at the result of the sync:

```bash
argocd app get web --refresh > /dev/null
sleep 15
kubectl get application web -n argocd
argocd app get web | grep -E 'Sync Status|ClusterRole|Deployment'
kubectl get clusterrole web-reader
```

**3. (host)** Undo it:

```bash
git revert --no-edit HEAD
git push
```

**4. (VM)** Refresh and check:

```bash
argocd app get web --refresh > /dev/null
sleep 15
kubectl get application web -n argocd
```

## Questions

1. Was the ClusterRole created?
2. What did Argo CD say about it?
3. Compare with exercise 003: where did the project stop each mistake?

<details>
<summary>Solution</summary>

1. No (`NotFound`).
2. The app was `OutOfSync` (health still `Healthy`). The ClusterRole was listed as `SyncFailed` with `resource rbac.authorization.k8s.io:ClusterRole is not permitted in project web-team`, and as `Missing`. The Deployment stayed `Synced` and kept running.
3.

| Exercise | Mistake | Stopped at | What you see |
|---|---|---|---|
| 003 | The Application asks for a wrong destination | The whole Application | `InvalidSpecError`, sync status `Unknown` |
| 004 | The workload contains a kind that is not allowed | That one resource | Sync fails for the resource, app `OutOfSync` |

In both cases nothing outside the project's limits reached the cluster.

</details>

## Cleanup

None — the revert in task 3 was the cleanup.
