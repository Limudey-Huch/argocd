# Exercise 002 — A Project for web

**Chapter:** 04 AppProjects | **Time:** ~15 min

## Goal

Write an AppProject in Git that allows exactly what `web` needs, and move `web` into it.

**Needs:** `root` and `web` from chapter 03.

## Tasks

**1. (host)** Write the project. `root` reads all of `control/`, so it will deploy it:

```bash
cd <mount-point>/argocd-lab
mkdir -p control/projects
cat > control/projects/web-team.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: web-team
  namespace: argocd
spec:
  description: Apps of the web team
  sourceRepos:
    - $(git remote get-url origin)
  destinations:
    - server: https://kubernetes.default.svc
      namespace: web
  clusterResourceWhitelist:
    - group: ""
      kind: Namespace
EOF
```

| Field | Meaning |
|---|---|
| `sourceRepos` | Repositories the project's Applications may read |
| `destinations` | Cluster + namespace pairs they may deploy to |
| `clusterResourceWhitelist` | Cluster-scoped kinds they may create. Here only `Namespace` (group `""` is the core API). Without this list: none |
| no `namespaceResourceWhitelist` | Any namespaced kind (Deployment, Service …) is allowed |

**2. (host)** Move `web` into the project, then commit and push both changes together:

```bash
sed -i.bak 's/project: default/project: web-team/' control/apps/web.yaml && rm control/apps/web.yaml.bak
grep project: control/apps/web.yaml
git add control
git commit -m "Add the web-team project and move web into it"
git push
```

**3. (VM)** Refresh `root` and look:

```bash
argocd app get root --refresh > /dev/null
sleep 15
argocd proj list
kubectl get applications -n argocd -o custom-columns=NAME:.metadata.name,PROJECT:.spec.project,SYNC:.status.sync.status,HEALTH:.status.health.status
```

## Questions

1. Who created the `web-team` project?
2. Is `web` still `Synced` and `Healthy` inside the stricter project? Why?
3. Why did the project need `Namespace` in `clusterResourceWhitelist`?

<details>
<summary>Solution</summary>

1. `root`. It is a file in `control/`, like the Applications. Policy is desired state too, and it goes through Git.
2. Yes. Everything `web` deploys fits the project: it reads `argocd-lab`, deploys to namespace `web`, and creates one cluster-scoped object — the Namespace.
3. A Namespace is cluster-scoped (it is not inside a namespace). A project allows **no** cluster-scoped kinds unless they are listed. Without the line, the sync of the Namespace would be refused.

</details>

## Cleanup

None. Keep the project — the next exercises test it.
