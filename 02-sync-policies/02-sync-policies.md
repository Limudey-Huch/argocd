# 02 — Sync Policies

When Argo CD acts by itself: automatic sync follows Git, self-heal undoes live drift, and prune deletes what was removed from Git.

**Before you start:** [chapter 01](../01-first-application/01-first-application.md) — an Application, manual sync, and sync vs health.

This chapter explains. The hands-on part is in the [exercises](exercises/README.md).

---

## Goals

By the end of this chapter you can:

- Explain the three switches of `syncPolicy.automated`: automatic sync, self-heal and prune.
- Describe which kind of difference each switch reacts to.
- Explain why prune is off by default, and when to turn it on.
- Explain which fields Argo CD compares, and why a live label is not drift.

---

## 1. The problem: manual sync leaves a gap

In chapter 01 every change needed two steps: `git push`, then `argocd app sync`. Between them, Git and the cluster differ. And a live edit (`kubectl scale`) was only **reported** as `OutOfSync` — nobody undid it.

A difference between Git and the cluster can come from two directions:

```text
           Git changed                         cluster changed
   (a new commit was pushed)            (someone ran kubectl edit / scale / delete)
               │                                       │
               ▼                                       ▼
      automatic sync deploys it            self-heal puts Git's value back
               │
               └── object removed from Git? ──► prune deletes it
```

Each direction has its own switch.

---

## 2. The three switches

```yaml
spec:
  syncPolicy:
    automated:
      enabled: true     # sync when Git has a new commit
      selfHeal: true    # undo live changes
      prune: true       # delete objects that were removed from Git
```

| Switch | Reacts to | What it does | Default |
|---|---|---|---|
| `enabled` | A **new commit** that differs from the cluster | Syncs by itself, like `argocd app sync` | off (no `automated` block) |
| `selfHeal` | A **live change**: an edited or deleted object | Applies Git's version again, within seconds | `false` |
| `prune` | An object that is in the cluster but **no longer in Git** | Deletes it | `false` |

They build on each other: `selfHeal` and `prune` only work when `automated` is enabled.

### Automatic sync follows Git, not the cluster

With only `enabled: true`, Argo CD syncs once per new commit. A live edit is not a new commit, so it stays — the app shows `OutOfSync` and nothing happens. That surprises people: "automatic" means "deploy Git automatically", not "keep the cluster equal to Git".

---

## 3. Self-heal

Self-heal closes the second direction. Argo CD watches the live objects; when one differs from Git, it syncs again.

| Live action | With self-heal |
|---|---|
| `kubectl scale --replicas=8` | Back to Git's replicas in a few seconds |
| `kubectl set image` | Back to Git's image |
| `kubectl delete deployment` | The Deployment is created again from Git |
| Drift that existed **before** self-heal was turned on | Repaired as soon as it is turned on |

This is the reconciliation loop of the Kubernetes course (chapter 02), one level up: the ReplicaSet controller keeps the Pods matching the Deployment; Argo CD keeps the Deployment matching Git.

> With self-heal on, **every** change goes through Git — even in an emergency. A live fix is undone within seconds. That is the goal, and the cost. In a real emergency, fix it in Git, or turn self-heal off in Git first.

---

## 4. Prune

Removing a file from Git does **not** delete the object by default:

```text
git rm service.yaml  ──►  Service still running
                          app: OutOfSync (the Service is extra)
                          controller: "need to prune extra resources only
                                       but automated prune is disabled"
```

Why the safe default? Deleting is the dangerous direction. A wrong `path`, a renamed folder or a bad merge looks to Argo CD exactly like "these objects were removed". With prune off, the result is a warning. With prune on, it is a delete — maybe of a database.

| | `prune: false` | `prune: true` |
|---|---|---|
| File removed from Git | Object stays, app `OutOfSync` | Object deleted, app `Synced` |
| Who deletes | A person: `argocd app sync --prune`, or the UI | Argo CD |
| Good for | Apps with data, while learning | Stateless apps, when Git is reviewed |

> Self-heal does **not** delete. It repairs objects that are in Git. Deleting is only `prune`.

Two notes:

- Turning a switch on changes the policy, not Git. Argo CD acts on the next refresh — or run `argocd app get <app> --refresh`.
- Deleting the **Application** is different again: its finalizer deletes everything it deployed (chapter 01), whatever `prune` says.

---

## 5. What Argo CD compares

Argo CD compares only the fields that **Git sets**:

| Live change | Field in Git? | Drift? | With self-heal |
|---|---|---|---|
| `replicas: 8` | yes | yes | undone |
| image `nginx:1.28` | yes | yes | undone |
| label `owner=oncall` | no | no | stays |
| annotation on the Namespace | no | no | stays |
| `status`, defaults filled in by Kubernetes | no | no | stays |

Other controllers and people add fields all the time. If every extra field were drift, nothing would ever be `Synced`. This is the same rule as `kubectl apply` in the Kubernetes course (chapter 04): the file owns the fields it sets, and nothing else.

> A field you **want** to manage must be written in Git. A field you leave out is left to others.

---

## 6. Which policy when

| Situation | Policy |
|---|---|
| Learning, or you want to approve each deploy | No `automated` (manual sync) |
| Deploy every commit, but allow live debugging | `enabled: true` |
| Git is the only way to change the app | `enabled` + `selfHeal` |
| Same, and deleted files must disappear | `enabled` + `selfHeal` + `prune` |

From chapter 03 on, the lab uses all three.

---

## Summary

- `automated.enabled` syncs when **Git** changes. It does not react to live edits.
- `selfHeal` undoes **live** changes — edits and deletes — within seconds.
- `prune` deletes objects that were **removed from Git**. It is off by default because deleting is dangerous.
- Argo CD compares only the fields Git sets; live labels and annotations are not drift.
- With self-heal on, every change — even an emergency fix — goes through Git.

### Check yourself

1. Automatic sync is on, self-heal is off. Someone scales the Deployment live. What happens?
2. Self-heal is on. Someone deletes the Deployment. What happens?
3. You remove a file from Git; prune is off. What is the app's status, and is the object deleted?
4. Why is prune off by default?
5. Self-heal is on. Someone adds a live label. Does Argo CD remove it? Why?

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Pushed, but nothing deployed for a few minutes | Argo CD reads Git on a timer (~3 min) | `argocd app get <app> --refresh`, or a GitHub webhook |
| Live edit stays, app `OutOfSync` | `selfHeal` is off | Turn it on, or sync by hand |
| My emergency fix keeps disappearing | `selfHeal` is on | Make the fix in Git |
| Object removed from Git is still running | `prune` is off | Turn on prune, or `argocd app sync <app> --prune` |
| Turned on prune, still nothing | The policy change waits for the next refresh | `argocd app get <app> --refresh` |
| Sync status `Unknown`, `ComparisonError` … `no such host` | Argo CD cannot resolve `github.com` — auto-sync is skipped while the status is `Unknown` | See the DNS step in the [installation guide](../installation-guide.md) |
| A live label survives self-heal | Git does not set that field | Expected. Put it in Git if Git should own it |

---

## Exercises

One switch at a time — automatic sync, self-heal, prune: [exercises/](exercises/README.md)

---

## Further reading

- [Argo CD — Automated sync policy](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)
- [Argo CD — Sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/)
- [Argo CD — Diffing customization](https://argo-cd.readthedocs.io/en/stable/user-guide/diffing/)
