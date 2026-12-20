# Exercises — 05 Environments with Kustomize

Short, in-class exercises: one base and two overlays, one Application per environment, a promotion from dev to staging, and a collision of two owners. Do them in order — each one uses the result of the one before.

**Before you start:** `root` from [chapter 03](../../03-root-application/exercises/README.md), the read-only clone in `~/labs/03/repo`, and chapter [05-environments-with-kustomize](../05-environments-with-kustomize.md) read.

| # | Exercise | Time |
|---|---|---|
| 001 | [Base and overlays](001-base-and-overlays.md) | 15 min |
| 002 | [One Application per environment](002-one-application-per-environment.md) | 15 min |
| 003 | [Promote a version](003-promote-a-version.md) | 10 min |
| 004 | [Two owners](004-two-owners.md) | 15 min |

Commands run in two places:

| Tag | Where | What runs there |
|---|---|---|
| **(host)** | Your computer, in `<mount-point>/argocd-lab` | `git` only |
| **(VM)** | The lab VM | `kubectl` and `argocd`; `git pull` in the read-only clone |

The repository in this chapter:

```text
argocd-lab/
├── control/
│   ├── apps/shop-dev.yaml, shop-staging.yaml
│   └── projects/shop-team.yaml
└── workloads/shop/
    ├── base/                  deployment, service, kustomization
    └── overlays/
        ├── dev/               namespace, kustomization (1 replica)
        └── staging/           namespace, kustomization (2 replicas)
```

Each exercise has: a goal, tasks, questions to answer, a hidden solution, and a cleanup step.
Try to answer the questions **before** opening the solution.
