# Exercises — 02 Sync Policies

Short, in-class exercises: turn on automatic sync, self-heal and prune one at a time, and see exactly what each one does. Do them in order — each one uses the app from the one before.

**Before you start:** the `argocd-lab` repository and its repository Secret from [chapter 01](../../01-first-application/exercises/README.md), and chapter [02-sync-policies](../02-sync-policies.md) read.

| # | Exercise | Time |
|---|---|---|
| 001 | [Automatic sync](001-automatic-sync.md) | 15 min |
| 002 | [Self-heal](002-self-heal.md) | 10 min |
| 003 | [Prune](003-prune.md) | 10 min |
| 004 | [Fields Git does not set](004-fields-git-does-not-set.md) | 10 min |

Commands run in two places:

| Tag | Where | What runs there |
|---|---|---|
| **(host)** | Your computer, in `<mount-point>/argocd-lab` | `git` only |
| **(VM)** | The lab VM, in `~/labs/02` | `kubectl` and `argocd` only |

Each exercise has: a goal, tasks, questions to answer, a hidden solution, and a cleanup step.
Try to answer the questions **before** opening the solution.
