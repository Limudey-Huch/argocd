# Exercises — 07 Helm and ApplicationSets

Short, in-class exercises: write a small Helm chart, let an ApplicationSet turn folders into Applications, add and remove an environment with a commit, and see what a live deletion of a generated Application costs. Do them in order — each one uses the result of the one before.

**Before you start:** `root` from [chapter 03](../../03-root-application/exercises/README.md), and chapter [07-helm-and-applicationsets](../07-helm-and-applicationsets.md) read. You do not need Helm installed — Argo CD runs it.

| # | Exercise | Time |
|---|---|---|
| 001 | [A Helm chart](001-a-helm-chart.md) | 15 min |
| 002 | [An ApplicationSet](002-an-applicationset.md) | 15 min |
| 003 | [Add an environment](003-add-an-environment.md) | 10 min |
| 004 | [Remove and delete](004-remove-and-delete.md) | 10 min |

Commands run in two places:

| Tag | Where | What runs there |
|---|---|---|
| **(host)** | Your computer, in `<mount-point>/argocd-lab` | `git` only |
| **(VM)** | The lab VM | `kubectl` and `argocd` |

The repository in this chapter:

```text
argocd-lab/
├── control/
│   ├── applicationsets/store.yaml      one ApplicationSet → store-dev, store-prod, …
│   └── projects/store-team.yaml        namespaces store*
└── workloads/store/
    ├── chart/
    │   ├── Chart.yaml
    │   ├── values.yaml                 defaults
    │   └── templates/                  namespace, configmap, deployment + service
    └── environments/
        ├── dev/values.yaml             only what differs
        └── prod/values.yaml
```

Each exercise has: a goal, tasks, questions to answer, a hidden solution, and a cleanup step.
Try to answer the questions **before** opening the solution.
