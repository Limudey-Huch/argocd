# 04 — AppProjects

Guardrails for Applications: which repositories they may read, where they may deploy, and which kinds they may create — written in Git, like everything else.

**Before you start:** [chapter 03](../03-root-application/03-root-application.md) — `root`, `control/`, and Argo CD managing its own objects.

This chapter explains. The hands-on part is in the [exercises](exercises/README.md).

---

## Goals

By the end of this chapter you can:

- Explain what an AppProject limits, and what the `default` project allows.
- Write an AppProject with source, destination and cluster-resource limits.
- Tell where a project stops a mistake: the whole Application, or one resource.
- Explain why the project itself must live in Git, under `root`.

---

## 1. The problem: an Application can do anything

Every Application so far used `project: default`:

```yaml
# AppProject "default", as installed
spec:
  sourceRepos: ['*']                                # any repository
  destinations: [{server: '*', namespace: '*'}]     # any cluster, any namespace
  clusterResourceWhitelist: [{group: '*', kind: '*'}]  # any cluster-scoped kind
```

So one wrong line in an Application — or in a workload folder — can deploy into `kube-system`, read from a stranger's repository, or create a `ClusterRole` that gives everyone admin rights. Argo CD runs with wide rights in the cluster; without limits, so does anyone who can change Git.

> Automation answers **when** Argo CD acts (chapter 02). A project answers **whether** the action is allowed.

---

## 2. What an AppProject limits

```text
                 AppProject web-team
            "is this delivery allowed?"
                         │
                         ▼
  Git ───────────►  Application web  ───────────►  Kubernetes
                  project: web-team
```

| Field | Limits | Example |
|---|---|---|
| `sourceRepos` | Which repositories the Applications may read | only `argocd-lab` |
| `destinations` | Which cluster + namespace pairs they may deploy to | in-cluster, namespace `web` |
| `clusterResourceWhitelist` | Which **cluster-scoped** kinds they may create | only `Namespace` |
| `namespaceResourceWhitelist` / `…Blacklist` | Which namespaced kinds | (not set = all allowed) |

```yaml
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: web-team
  namespace: argocd
spec:
  description: Apps of the web team
  sourceRepos:
    - https://github.com/<your-user>/argocd-lab.git
  destinations:
    - server: https://kubernetes.default.svc
      namespace: web
  clusterResourceWhitelist:
    - group: ""          # the core API group
      kind: Namespace
```

An Application joins a project with one field: `spec.project: web-team`.

> **Cluster-scoped kinds are denied unless listed.** A Namespace is cluster-scoped, so a workload that creates its own Namespace needs `Namespace` in the whitelist. A `ClusterRole`, `ClusterRoleBinding` or `CustomResourceDefinition` is denied — that is usually the point.

---

## 3. Where a project stops a mistake

The project is checked at two different points:

| Mistake | Example | Checked | What you see |
|---|---|---|---|
| The **Application** asks for something not allowed | `destination.namespace: default` | Before anything is compared | Sync and health `Unknown`, condition `InvalidSpecError` |
| The **workload** contains something not allowed | a `ClusterRole` in `workloads/web` | Per resource, during sync | App `OutOfSync`; that resource `SyncFailed: … is not permitted in project web-team`; the rest stay `Synced` |

In both cases, nothing outside the limits reaches the cluster, and what was running keeps running. The error is an **Application condition**, not a Pod error — look at `status.conditions` and the resource list, not at `kubectl get pods`.

> When the fix is reverted, `root` restores the Application at once, but the Application may keep its old error until its **own** next refresh. Two layers, two refreshes: `argocd app get <app> --refresh`.

---

## 4. The project is desired state too

A project only protects you if it cannot be quietly changed. So it lives where Applications live — in `control/`, deployed by `root`:

```text
control/
├── apps/web.yaml            Application: "deploy workloads/web to namespace web"   ← the request
└── projects/web-team.yaml   AppProject:  "web-team may deploy only to namespace web" ← the permission
```

| Change | Result |
|---|---|
| `kubectl patch appproject web-team …` (allow `*`) | `root` self-heals it back within seconds |
| A commit that adds a destination | Stays — reviewed, with history |

### Who guards `control/`?

In this lab, anyone who can push can also write `project: default` in an Application, or widen `web-team`. In a real setup:

- `control/` is reviewed by the platform team — for example with GitHub **CODEOWNERS** and required reviews.
- `workloads/<app>/` is owned by each app team.
- The `default` project is restricted so it allows nothing, and every Application must name a real project.

The project gives teams freedom **inside** a boundary; Git review protects the boundary.

### Delete Applications before their project

An Application's finalizer needs its project to finish: it checks the project before it deletes anything. If the project is deleted first, the Application is stuck with `DeletionError: error getting app project … not found`, and so is everything above it.

That is exactly what happens when `root` is deleted (chapter 03, exercise 005) once `control/` contains a project: `root`'s finalizer deletes the project and the Applications at the same time.

| To remove | Safe order |
|---|---|
| One app and its project | Two commits: first `git rm` the Application, wait until it is gone; then `git rm` the project |
| Everything (`root`) | First remove `control/apps/*` in Git and wait; then delete `root` |
| Already stuck | Apply the project again from Git (`kubectl apply -f repo/control/projects/<name>.yaml` from the read-only clone), then `argocd app get <app> --hard-refresh`; the finalizer finishes and `root` deletes the project again |

---

## 5. Projects and Kubernetes RBAC

Both say "who may do what", at different layers:

| | Kubernetes RBAC | AppProject |
|---|---|---|
| Limits | Requests to the Kubernetes API | What an Argo CD Application may deploy |
| Subject | A user or a ServiceAccount | An Application (and, with `roles`, Argo CD users) |
| Checked by | The API server | The Argo CD controller, before it calls the API |

A project does not replace RBAC — Argo CD's own ServiceAccount still has wide rights. The project is how Argo CD decides, per Application, which of those rights to use.

---

## Summary

- `default` allows any repository, any destination, any kind. Real apps need a project.
- An AppProject limits `sourceRepos`, `destinations`, and cluster-scoped kinds (denied unless listed).
- A wrong destination stops the whole Application (`InvalidSpecError`); a forbidden kind fails only that resource.
- The project is a file in `control/`, deployed and self-healed by `root`. Change it with a commit.
- The boundary is only as strong as the review of `control/`.
- Delete Applications **before** their project, or their finalizer gets stuck.

### Check yourself

1. What does the `default` project allow?
2. Your workload creates its own Namespace, and the sync fails. What is missing in the project?
3. An Application shows `InvalidSpecError`. Is it a Pod problem? Where do you look?
4. Someone patches the project live to allow every namespace. What happens?
5. What stops a developer from switching their Application to `project: default`?

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `InvalidSpecError: … do not match any of the allowed destinations` | Destination not in the project | Fix the Application, or add the destination to the project — in Git |
| `… is not permitted in project` on one resource | Cluster-scoped kind not in `clusterResourceWhitelist` | Add the kind in Git, or remove the resource |
| `application repo … is not permitted in project` | `repoURL` not in `sourceRepos` (often SSH vs HTTPS) | Use the exact same URL in both |
| `Application referencing project … which does not exist` | The project is not created yet, or has a different name | Check `argocd proj list`; it appears after `root` syncs |
| Fixed in Git, error still shown | The Application has not refreshed itself | `argocd app get <app> --refresh` |
| A live change to the project is undone | `root` self-heals `control/projects/` | Change the file in Git |
| Deleting an Application (or `root`) hangs; `DeletionError: error getting app project … not found` | The project was deleted before the Application | Apply the project again from Git, then `--hard-refresh` the Application (section 4) |

---

## Exercises

Write a project, break its rules, and try to get around it: [exercises/](exercises/README.md)

---

## Further reading

- [Argo CD — Projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/)
- [Argo CD — Declarative setup: projects](https://argo-cd.readthedocs.io/en/stable/operator-manual/declarative-setup/#projects)
- [GitHub — About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
