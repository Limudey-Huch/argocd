# 06 — Sync Waves and Hooks

Apply objects in a fixed order, and run checks before and after a sync — because `Healthy` does not mean "works".

**Before you start:** [chapter 05](../05-environments-with-kustomize/05-environments-with-kustomize.md) — one Application per environment, and the "project does not exist" race.

This chapter explains. The hands-on part is in the [exercises](exercises/README.md).

---

## Goals

By the end of this chapter you can:

- Explain how Argo CD orders the objects of one sync, and what a **sync wave** changes.
- Describe what Argo CD waits for between waves.
- Write a **hook** — a Job that runs before, during or after a sync — and choose its delete policy.
- Explain why an app can be `Synced` and `Healthy` and still be broken, and how a `PostSync` test catches it.
- Recover when a failed sync blocks a fix.

---

## 1. The problem: order and proof

A sync applies many objects at once. Two things are missing:

| Missing | Example |
|---|---|
| **Order** | `root` creates a project and its Application in the same sync. The Application is checked before the project exists (chapter 05). An `api` starts before the `db` it needs |
| **Proof** | Every object is `Healthy`, but a Service points at the wrong port. Nothing in Argo CD's health checks sees it |

Kubernetes itself has no "start this after that". Argo CD adds two tools: **waves** for order, **hooks** for steps that are not part of the desired state.

---

## 2. The order of one sync

Argo CD splits a sync into **phases**, and each phase into **waves**:

```text
PreSync  ──►  Sync  ──►  PostSync           phases
              │
              ├─ wave -1   namespace          waves, lowest first
              ├─ wave  0   db                 (no annotation = 0)
              └─ wave  1   api
```

Inside one wave Argo CD still sorts by kind — Namespaces first, then ServiceAccounts, ConfigMaps, Services, Deployments… — and then by name.

A wave is an annotation, and its value is a string:

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-wave: "1"
```

### Between waves, Argo CD waits for health

```text
wave 0: apply db ──► wait until db is Healthy ──► wave 1: apply api
```

Not "until it exists" — until it is **healthy**. A Deployment is healthy when its Pods are ready, so a slow readiness probe holds back the next wave. If an object never becomes healthy, the later waves are never applied.

| Wave on | Effect |
|---|---|
| Objects inside an app | `db` before `api`, a namespace before everything |
| Files in `control/` (read by `root`) | A project before its Applications — the fix for the chapter 05 race |

> **Ordering is not readiness.** A wave decides when an object is *applied*. It does not keep `api` working if `db` restarts later. Apps should still retry their connections.

---

## 3. Hooks

A **hook** is an object with the annotation `argocd.argoproj.io/hook`. It is not part of the desired state: Argo CD creates it at a certain point of a sync, waits for it to finish, and does not compare it with Git.

| Hook | Runs | Typical use |
|---|---|---|
| `PreSync` | Before anything is applied | A database migration, a backup |
| `Sync` | With the normal objects | Rarely needed |
| `PostSync` | After all objects are applied **and healthy** | A smoke test, a notification |
| `SyncFail` | When the sync fails | Clean up, alert |

A hook is usually a Job. If it fails, the sync fails.

```yaml
metadata:
  generateName: smoke-test-            # a new name for every run
  annotations:
    argocd.argoproj.io/hook: PostSync
    argocd.argoproj.io/hook-delete-policy: HookSucceeded
```

### Delete policies

A Job that finished stays in the cluster. The delete policy says when Argo CD removes it:

| Policy | Deletes the hook | Good for |
|---|---|---|
| `BeforeHookCreation` (default) | Before the next run creates it again | A fixed `name:` |
| `HookSucceeded` | Right after it passes | `generateName:` — passing runs vanish, failed ones stay for their logs |
| `HookFailed` | Right after it fails | Rarely |

> With a fixed `name:`, Argo CD must delete the old Job before it creates the new one, and may briefly look at the old result. `generateName:` avoids that: every run is a new object.

### Hooks do not start a sync

A hook is not compared with Git, so adding or changing one does not make the app `OutOfSync`, and auto-sync does nothing. The hook runs at the **next** sync — a manual `argocd app sync`, or the next commit that changes a real object.

> A `PreSync` hook runs before the namespace of the app exists, on the very first sync. Create the namespace another way (another app, or `CreateNamespace=true`) before relying on one.

---

## 4. Healthy is not "works"

Argo CD's health checks look at **one object at a time**:

| Object | Healthy when |
|---|---|
| Deployment | Its Pods are updated and ready |
| Service | It exists |
| Job | It completed |

Now a Service with `targetPort: 8080` in front of nginx listening on 80:

```text
Deployment api   Healthy   (Pod ready)
Service api      Healthy   (exists)
api through the Service    Connection refused
```

Every object is fine. Only the path through them is broken. A `PostSync` Job that calls the Service — like a user would — is the only thing that sees it:

| | Without a smoke test | With a smoke test |
|---|---|---|
| App status | `Synced`, `Healthy` | `Synced`, `Healthy` |
| Last operation | `Succeeded` | `Failed: one or more synchronization tasks completed unsuccessfully` |
| Evidence | None | The failed Job and its log |

> The sync status says Git and the cluster match. The health says each object is fine. Neither says the app works — that is what the test is for.

---

## 5. When a sync fails

Auto-sync **retries** a failed sync — five times by default, with growing pauses — and then stops at `Failed: … (retried 5 times)`. Until then the operation is `Running: … Retrying attempt #N`.

Only one operation runs at a time. A fix pushed during the retries waits for them to end (several minutes), and the app shows `OutOfSync` meanwhile.

```text
bad commit ──► sync fails ──► retry, retry, retry …
fix commit ──► OutOfSync, waiting
                   argocd app terminate-op  ──►  auto-sync applies the fix
```

`argocd app terminate-op` stops the current operation. It changes nothing in the cluster or in Git — it only lets the next sync start.

---

## Summary

- A sync runs in phases (`PreSync`, `Sync`, `PostSync`), and each phase in waves, lowest first. No annotation means wave `0`.
- Argo CD applies the next wave only when the previous one is **healthy**. A wave on a project in `control/` fixes the chapter 05 race.
- A hook is a Job that runs at a point of the sync. It is not compared with Git, so changing it does not start a sync.
- `generateName` plus `HookSucceeded`: a new Job per run, passing runs removed, failed runs kept for their logs.
- `Synced` and `Healthy` do not mean the app works. A `PostSync` smoke test does.
- A failed sync is retried; `argocd app terminate-op` lets a fix through.

### Check yourself

1. Which objects are in wave `0`?
2. `db` is in wave 0 and `api` in wave 1. What exactly does Argo CD wait for before applying `api`?
3. You add a hook in a commit and push. Does it run? When?
4. Why can a Service with the wrong `targetPort` be `Healthy`?
5. A fix is pushed while a failed sync is retrying. What happens, and how do you speed it up?

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| The sync stops at one wave | An object in that wave never becomes healthy | `argocd app get <app>` — find the object that is not `Healthy` |
| A hook never ran | It was added without a change to real objects | `argocd app sync <app>` |
| `Running: … Retrying attempt #N` | A hook or an object failed; auto-sync retries | Read the failed Job's log; fix in Git |
| A fix in Git is not applied, app `OutOfSync` | The retries of the failed sync block it | `argocd app terminate-op <app>` |
| Failed hook Jobs pile up | `HookSucceeded` keeps failed runs | Expected — they are the evidence. They go with the namespace |
| `PreSync` hook fails on the first sync: namespace not found | The namespace is created in the `Sync` phase | Create the namespace before the app, or use a `Sync`-phase wave instead |

---

## Exercises

Waves, a PostSync smoke test, and an app that is healthy but broken: [exercises/](exercises/README.md)

---

## Further reading

- [Argo CD — Sync phases and waves](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/)
- [Argo CD — Resource hooks](https://argo-cd.readthedocs.io/en/stable/user-guide/resource_hooks/)
- [Argo CD — Resource health](https://argo-cd.readthedocs.io/en/stable/operator-manual/health/)
