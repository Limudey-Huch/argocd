# Exercise 001 — The Default Project

**Chapter:** 04 AppProjects | **Time:** ~5 min

## Goal

See what the built-in `default` project allows — everything — and which Applications use it.

**Needs:** `root` and `web` from chapter 03.

## Tasks

**1. (VM)** List the projects and look at `default`:

```bash
argocd proj list
kubectl get appproject default -n argocd -o yaml | sed -n '/^spec:/,$p'
```

**2. (VM)** Which project does each Application use?

```bash
kubectl get applications -n argocd -o custom-columns=NAME:.metadata.name,PROJECT:.spec.project
```

## Questions

1. What do `sourceRepos`, `destinations` and `clusterResourceWhitelist` say in `default`?
2. Which Applications use `default`?
3. The `web` Application has a mistake: its `path` points to a folder with a ClusterRole that gives everyone admin rights. What in `default` stops it?

<details>
<summary>Solution</summary>

1. `'*'` everywhere: any repository, any cluster and namespace, any cluster-scoped kind.
2. Both, `root` and `web`.
3. Nothing. With `default`, an Application can deploy anything, anywhere. A project is how you put limits on that.

</details>

## Cleanup

None.
