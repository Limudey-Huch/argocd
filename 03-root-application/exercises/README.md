# Exercises — 03 The Root Application

Short, in-class exercises: move the Applications into Git, create one `root` Application by hand, and from then on add, repair, remove and rebuild apps through Git. Do them in order — each one uses the result of the one before.

**Before you start:** the `argocd-lab` repository with `workloads/web` and the repository Secret from chapters 01–02, no Applications in the cluster, and chapter [03-root-application](../03-root-application.md) read.

| # | Exercise | Time |
|---|---|---|
| 001 | [The root Application](001-the-root-application.md) | 20 min |
| 002 | [Add an app with a commit](002-add-an-app-with-a-commit.md) | 10 min |
| 003 | [Self-heal one level up](003-self-heal-one-level-up.md) | 10 min |
| 004 | [Remove an app with a commit](004-remove-an-app-with-a-commit.md) | 10 min |
| 005 | [Tear down and rebuild](005-tear-down-and-rebuild.md) | 10 min |

Commands run in two places:

| Tag | Where | What runs there |
|---|---|---|
| **(host)** | Your computer, in `<mount-point>/argocd-lab` | `git` — the only place you commit and push |
| **(VM)** | The lab VM, in `~/labs/03` | `kubectl` and `argocd`, plus a read-only clone used only for the bootstrap |

The repository from this chapter on:

```text
argocd-lab/
├── bootstrap/root.yaml     ← applied once by hand
├── control/apps/           ← Applications, deployed by root
│   └── web.yaml
└── workloads/web/          ← the app, deployed by the web Application
```

Each exercise has: a goal, tasks, questions to answer, a hidden solution, and a cleanup step.
Try to answer the questions **before** opening the solution.
