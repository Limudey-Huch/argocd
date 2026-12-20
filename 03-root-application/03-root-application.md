# 03 — The Root Application

Who creates the Applications? Put them in Git too, and let one `root` Application deploy them — created by hand once, and never again.

**Before you start:** [chapter 02](../02-sync-policies/02-sync-policies.md) — automatic sync, self-heal and prune.

This chapter explains. The hands-on part is in the [exercises](exercises/README.md).

---

## Goals

By the end of this chapter you can:

- Explain why an Application applied with `kubectl` is a gap in GitOps.
- Describe the **app of apps** pattern: a `root` Application that deploys Applications.
- Explain the **bootstrap** problem, and why exactly one object is created by hand.
- Follow the chain of reconciliation and of deletes from `root` down to the Pods.
- Rebuild every app on a cluster from Git.

---

## 1. The problem: the Application is still outside Git

In chapters 01–02 the workload was in Git, but the `web` Application was a file on the VM, applied with `kubectl`:

```text
Git:     workloads/web/*.yaml   ── reviewed, history, self-heal
VM:      ~/labs/02/web-app.yaml ── not reviewed, no history, no self-heal
```

The Application decides the most important things: which repository, which folder, which namespace, which sync policy. A live `kubectl patch` that turns off self-heal, or points `path` somewhere else, would not be noticed by anyone.

> An Application is desired state too. It belongs in Git, and something must reconcile it.

---

## 2. App of apps

An Application deploys whatever YAML is in its folder. Nothing says that YAML must be a Deployment — it can be **Applications**:

```text
root Application        path: control        →  deploys Applications
web Application         path: workloads/web  →  deploys Namespace, Deployment, Service
```

`root` is not a special kind. It is an ordinary `Application`; it is special only because of the folder it reads.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: root
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: default
  source:
    repoURL: https://github.com/<your-user>/argocd-lab.git
    targetRevision: main
    path: control
    directory:
      recurse: true          # include control/apps/, control/projects/ …
  destination:
    server: https://kubernetes.default.svc
    namespace: argocd        # Applications live in argocd
  syncPolicy:
    automated:
      enabled: true
      selfHeal: true
      prune: true
```

### The repository from now on

```text
argocd-lab/
├── bootstrap/
│   └── root.yaml           Application "root"  — applied once, by hand
├── control/                read by root
│   └── apps/
│       ├── web.yaml        Application "web"   → path: workloads/web
│       └── hello.yaml      Application "hello" → path: workloads/hello
└── workloads/              read by each app's Application
    ├── web/
    └── hello/
```

| Folder | Contains | Deployed by |
|---|---|---|
| `bootstrap/` | `root` | You, once (`kubectl apply`) |
| `control/` | Applications (and AppProjects, chapter 04) | `root` |
| `workloads/<app>/` | Kubernetes objects | The app's Application |

### One mechanism, three layers

```text
root            reads control/        ──►  Applications
  └─ web        reads workloads/web   ──►  Namespace, Deployment, Service
       └─ Deployment controller        ──►  ReplicaSet ──► Pods
```

Each layer has its own reconciler, and they all do the same thing: compare, then repair. With self-heal on `root`, a live change to an **Application** is undone just like a live change to a Deployment in chapter 02. Argo CD manages Argo CD.

---

## 3. The bootstrap problem

> If Argo CD learns about Applications from Git, who creates the first Application?

Nothing watches the repository until an Application exists. Git cannot create the first watcher. So the course allows **one** manual step:

```text
bootstrap/root.yaml  ── kubectl apply, once ──►  Application root
                                                     │
                                                     ▼
                                      from now on: git push → root → apps
```

Rules for that one step:

| Rule | Why |
|---|---|
| The file is in Git, committed and pushed, **before** it is applied | The manual step applies something that was reviewed |
| Apply the file from a clone of Git, not a file typed on the VM | What runs is exactly what Git says |
| Use it only to create `root` — or to recreate it after a full teardown | Every other change goes through Git |

The VM gets the file with a **read-only clone**, using Argo CD's token. The token cannot push, so Git work still happens only on the host.

> `root` is the only object without a parent. Nothing recreates it if it is deleted. That is why its file lives in `bootstrap/`, outside `control/`.

---

## 4. Adding, repairing and removing apps

With `root` in place, every change to the set of apps is a commit:

| You want to | Commit | What happens |
|---|---|---|
| Add an app | Add `workloads/<app>/` and `control/apps/<app>.yaml` | `root` creates the Application; it deploys the workload |
| Change an app's settings | Edit `control/apps/<app>.yaml` | `root` updates the Application |
| Remove an app | `git rm` both | `root` prunes the Application; its finalizer deletes the workload |

Live changes to Applications are repaired by `root`:

| Live action | Result |
|---|---|
| `kubectl patch application web …` (turn off self-heal) | `root` puts Git's value back in seconds |
| `kubectl delete application hello` | The finalizer deletes hello's objects; then `root` recreates the Application, which redeploys them |

---

## 5. The chain of deletes

Two things work together when an app is removed:

```text
git rm control/apps/hello.yaml
        │
        ▼
root, prune: true      ── deletes ──►  Application hello
        │
        ▼
hello's finalizer      ── deletes ──►  Namespace, Deployment …
        │
        ▼
Kubernetes (ownerReferences) ──────►  ReplicaSet, Pods
```

| Missing piece | Result |
|---|---|
| `prune: false` on `root` | The Application stays; `root` shows `OutOfSync` |
| No finalizer on `hello` | The Application is deleted, but its Namespace and Deployment stay — orphans nobody manages |

The same chain runs from the top when `root` itself is deleted: its finalizer deletes every Application, and their finalizers delete every workload. One delete removes the whole tree.

---

## 6. Rebuilding from Git

Because everything below `root` is in Git, a cluster can be rebuilt with:

1. Argo CD installed ([installation guide](../installation-guide.md)).
2. The repository Secret (chapter 01).
3. `kubectl apply -f bootstrap/root.yaml`.

Everything else — every Application, every workload, every replica count — comes back from Git. This is the real test of GitOps: if something cannot be rebuilt this way, it was not in Git.

---

## Summary

- An Application is desired state too; applied with `kubectl`, it is a gap.
- **App of apps:** `root` reads `control/` and deploys Applications; each Application deploys its workload.
- **Bootstrap:** Git cannot create the first watcher, so `root` is applied by hand — once, from the file in Git.
- Add, change and remove apps with commits. `root` self-heals live changes to Applications.
- Removal is a chain: `root` prunes the Application, its finalizer deletes the workload.
- The whole cluster's apps can be rebuilt from Git with one `kubectl apply`.

### Check yourself

1. Why is `root` an ordinary Application, and what makes it special?
2. Why can't Argo CD create `root` from Git?
3. Someone runs `kubectl patch` on the `web` Application. What happens, and who does it?
4. You `git rm` an app's Application file. Which two settings make its workload disappear?
5. The cluster is lost. What do you need to bring all apps back?

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `root` is `Synced` but has no children | Wrong `path`, or Applications in a subfolder without `recurse: true` | Check `path` and `directory.recurse` |
| A new app does not appear after a push | `root` has not refreshed | `argocd app get root --refresh` |
| A child Application is `Unknown`: `repository not found` | Its `repoURL` differs from the repository Secret's `url` (e.g. SSH vs HTTPS) | Use the exact `https://` URL in every Application |
| Removed an app, but its namespace is still there | The Application had no finalizer | Add the finalizer in Git; delete the orphans by hand once |
| Deleting `root` takes a minute | It waits for every finalizer below it | Expected |
| `kubectl apply -f root.yaml` creates `root` but the file differs from Git | The file was written on the VM | Apply only from a clone of the repository |

---

## Exercises

Bootstrap once, then add, repair, remove and rebuild through Git: [exercises/](exercises/README.md)

---

## Further reading

- [Argo CD — Cluster bootstrapping (app of apps)](https://argo-cd.readthedocs.io/en/stable/operator-manual/cluster-bootstrapping/)
- [Argo CD — App deletion and finalizers](https://argo-cd.readthedocs.io/en/stable/user-guide/app_deletion/)
- [Argo CD — Directory source (recurse)](https://argo-cd.readthedocs.io/en/stable/user-guide/directory/)
