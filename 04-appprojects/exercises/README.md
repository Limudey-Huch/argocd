# Exercises — 04 AppProjects

Short, in-class exercises: write a project in Git that limits what `web` may deploy, break its rules on purpose, and see who guards the project itself. Do them in order — each one uses the result of the one before.

**Before you start:** `root` and `web` from [chapter 03](../../03-root-application/exercises/README.md), and chapter [04-appprojects](../04-appprojects.md) read.

| # | Exercise | Time |
|---|---|---|
| 001 | [The default project](001-the-default-project.md) | 5 min |
| 002 | [A project for web](002-a-project-for-web.md) | 15 min |
| 003 | [A destination the project denies](003-a-destination-the-project-denies.md) | 10 min |
| 004 | [A kind the project denies](004-a-kind-the-project-denies.md) | 10 min |
| 005 | [Who guards the project](005-who-guards-the-project.md) | 10 min |

Commands run in two places:

| Tag | Where | What runs there |
|---|---|---|
| **(host)** | Your computer, in `<mount-point>/argocd-lab` | `git` only |
| **(VM)** | The lab VM | `kubectl` and `argocd` only |

The repository after this chapter:

```text
argocd-lab/
├── bootstrap/root.yaml
├── control/
│   ├── apps/web.yaml            ← project: web-team
│   └── projects/web-team.yaml   ← new
└── workloads/web/
```

Each exercise has: a goal, tasks, questions to answer, a hidden solution, and a cleanup step.
Try to answer the questions **before** opening the solution.
