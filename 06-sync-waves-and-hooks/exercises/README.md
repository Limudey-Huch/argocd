# Exercises — 06 Sync Waves and Hooks

Short, in-class exercises: deploy an app in a fixed order, add a test that runs after every sync, and watch that test catch an app that is `Healthy` but does not work. Do them in order — each one uses the result of the one before.

**Before you start:** `root` from [chapter 03](../../03-root-application/exercises/README.md), and chapter [06-sync-waves-and-hooks](../06-sync-waves-and-hooks.md) read.

| # | Exercise | Time |
|---|---|---|
| 001 | [Sync waves](001-sync-waves.md) | 15 min |
| 002 | [A PostSync smoke test](002-a-postsync-smoke-test.md) | 10 min |
| 003 | [Healthy, but broken](003-healthy-but-broken.md) | 15 min |

Commands run in two places:

| Tag | Where | What runs there |
|---|---|---|
| **(host)** | Your computer, in `<mount-point>/argocd-lab` | `git` only |
| **(VM)** | The lab VM | `kubectl` and `argocd` |

The repository in this chapter:

```text
argocd-lab/
├── control/
│   ├── apps/orders.yaml
│   └── projects/orders-team.yaml     wave -1
└── workloads/orders/
    ├── namespace.yaml                wave -1
    ├── db.yaml                       wave 0 (no annotation)
    ├── api.yaml                      wave 1
    └── smoke-test.yaml               PostSync hook (exercise 002)
```

Each exercise has: a goal, tasks, questions to answer, a hidden solution, and a cleanup step.
Try to answer the questions **before** opening the solution.
