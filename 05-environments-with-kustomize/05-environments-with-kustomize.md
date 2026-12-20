# 05 — Environments with Kustomize

One base, one overlay per environment, one Application per overlay — and promotion as a one-line commit.

**Before you start:** [chapter 04](../04-appprojects/04-appprojects.md) — AppProjects, and the safe order for deleting Applications.

This chapter explains. The hands-on part is in the [exercises](exercises/README.md).

---

## Goals

By the end of this chapter you can:

- Explain what Kustomize is, and what belongs in a **base** and in an **overlay**.
- Describe how Argo CD renders a Kustomize folder.
- Lay out a repository with one Application per environment.
- Promote a version from dev to staging with a commit.
- Explain why two Applications must never deploy the same objects.

---

## 1. The problem: the same app, several environments

`shop` runs in dev and in staging. Most of the YAML is the same; a few values differ:

| | dev | staging |
|---|---|---|
| Namespace | `shop-dev` | `shop-staging` |
| Replicas | 1 | 2 |
| Image tag | the newest | the one that passed dev |
| Everything else | same | same |

Copying the whole folder per environment works — until someone fixes a bug in one copy and forgets the other. We want the shared part written **once**, and each environment to say only what is different.

---

## 2. Kustomize

Kustomize is built into `kubectl` (`kubectl kustomize`, `kubectl apply -k`). It has no variables and no templates. It takes plain YAML and **patches** it:

```text
workloads/shop/
├── base/                       shared by every environment
│   ├── deployment.yaml
│   ├── service.yaml
│   └── kustomization.yaml      resources: [deployment.yaml, service.yaml]
└── overlays/
    ├── dev/
    │   ├── namespace.yaml
    │   └── kustomization.yaml  base + namespace shop-dev, 1 replica, tag …
    └── staging/
        ├── namespace.yaml
        └── kustomization.yaml  base + namespace shop-staging, 2 replicas, tag …
```

An overlay's `kustomization.yaml`:

```yaml
namespace: shop-staging        # put every namespaced object here
resources:
  - ../../base                 # everything in the base
  - namespace.yaml             # plus files only this overlay has
images:
  - name: nginx                # every container using nginx …
    newTag: "1.28"             # … gets this tag
replicas:
  - name: shop                 # the Deployment called shop …
    count: 2                   # … gets 2 replicas
```

| Field | Does |
|---|---|
| `resources` | Files or folders to include. A folder must have its own `kustomization.yaml` |
| `namespace` | Sets `metadata.namespace` on every namespaced object |
| `images` | Changes image names or tags, without editing the base |
| `replicas` | Changes the replica count of a named Deployment |
| `patches` | Any other change, as a small piece of YAML (not needed in this chapter) |

`kubectl kustomize overlays/staging` prints the result: plain Kubernetes YAML. Nothing in it says Kustomize was used.

| Belongs in the base | Belongs in an overlay |
|---|---|
| The Deployment, Service, probes, ports | The namespace |
| The image **name** | The image **tag** of this environment |
| A default replica count | This environment's replica count |
| | Objects only this environment has |

---

## 3. Argo CD renders it for you

An Application that points at an overlay needs nothing special:

```yaml
spec:
  source:
    path: workloads/shop/overlays/staging   # a folder with kustomization.yaml
```

The repo-server sees `kustomization.yaml`, runs Kustomize, and compares the result with the cluster. The Application's `status.sourceType` says `Kustomize`; for a plain folder like `workloads/web` it says `Directory`.

### One Application per environment

```text
control/apps/shop-dev.yaml       ──►  overlays/dev      ──►  namespace shop-dev
control/apps/shop-staging.yaml   ──►  overlays/staging  ──►  namespace shop-staging
control/projects/shop-team.yaml       allows shop-dev and shop-staging only
```

Each environment has its own Application, so each has its own sync status, health, history and sync policy. Breaking dev does not touch staging.

> When `root` creates a project and its Applications in the same sync, the Applications may first show `Application referencing project … which does not exist`. They recover within a minute or two. Chapter 06 orders them with sync waves.

---

## 4. Promotion is a commit

Releasing a new version:

```text
1. commit: overlays/dev      newTag "1.27" → "1.28"   →  shop-dev runs 1.28
2. test dev
3. commit: overlays/staging  newTag "1.27" → "1.28"   →  shop-staging runs 1.28
```

| | Promotion by commit | `kubectl set image` in staging |
|---|---|---|
| What changes | One line in one overlay | The live Deployment |
| Review | A pull request | None |
| History | `git log overlays/staging` | None |
| Survives | Yes | Undone by self-heal |
| Other environments | Untouched | Untouched — but now differ from Git |

The overlay's own settings (replicas, namespace) do not move with the promotion. Only the version does.

---

## 5. One object, one owner

Argo CD marks every object it deploys with a **tracking annotation**:

```text
argocd.argoproj.io/tracking-id: shop-dev:apps/Deployment:shop-dev/shop
                                 └ app ─┘
```

If two Applications render the same object into the same place — for example a copy of `shop-dev` with another name — both claim it:

| | What you see |
|---|---|
| The first owner (`shop-dev`) | `Synced`, `Healthy`, **no warning** |
| The second (`shop-dev-copy`) | `OutOfSync`, condition `SharedResourceWarning: Deployment/shop is part of applications …` |
| The annotation | Still names the first owner |

Why it matters:

- Two reconcilers can change or delete the same object. A new `path`, a `prune`, or a deleted Application on one side affects the other.
- Only one side shows a warning. Someone looking at `shop-dev` sees nothing wrong.
- The fix is in Git: remove the duplicate Application. Deleting it live is not enough — `root` recreates it.

> A finalizer deletes only the objects whose tracking annotation names its Application. Here the copy owned nothing, so removing it deleted nothing.

**Review rule:** no two files in `control/apps/` may use the same `path` and the same destination namespace.

---

## Summary

- Kustomize: a **base** with the shared YAML, an **overlay** per environment with only the differences. No templates.
- Argo CD runs Kustomize whenever the `path` has a `kustomization.yaml` (`sourceType: Kustomize`).
- One Application per environment: separate status, history and policy.
- Promotion = change the tag in the next environment's overlay, with a commit.
- One object, one Application. A duplicate shows `SharedResourceWarning` — but only on one side.

### Check yourself

1. What goes in the base, and what in an overlay?
2. Where does Argo CD learn that a folder is Kustomize?
3. How do you promote dev's version to staging? What does the commit change?
4. Why one Application per environment, and not one for both?
5. Two Applications deploy the same overlay to the same namespace. Which one shows a warning?

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `kustomize build … failed`, `ComparisonError` | A path in `resources` is wrong, or YAML is broken | Run `kubectl kustomize <overlay>` in the read-only clone |
| Objects land in the wrong namespace | No `namespace:` in the overlay | Add it to the overlay, not the base |
| The tag did not change | `images.name` does not match the image name in the base | Use the name without the tag (`nginx`) |
| `Application referencing project … which does not exist` right after a push | Project and Application created in the same sync | Wait a minute, or order them with sync waves (chapter 06) |
| `SharedResourceWarning` | Two Applications render the same object | Remove the duplicate Application in Git |
| Promoted, but staging did not change | Staging has not refreshed | `argocd app get shop-staging --refresh` |

---

## Exercises

Base and overlays, one Application per environment, a promotion, and two owners: [exercises/](exercises/README.md)

---

## Further reading

- [Kustomize — kubernetes.io task](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/)
- [Argo CD — Kustomize](https://argo-cd.readthedocs.io/en/stable/user-guide/kustomize/)
- [Argo CD — Resource tracking](https://argo-cd.readthedocs.io/en/stable/user-guide/resource_tracking/)
