# Exercises — 01 Your First Application

Short, in-class exercises: connect a private repository, create an Application, and change the app only through Git. Do them in order — each one uses the result of the one before.

**Before you start:** Argo CD installed ([installation guide](../../installation-guide.md)), and chapter [01-first-application](../01-first-application.md) read.

| # | Exercise | Time |
|---|---|---|
| 000 | [Lab setup](000-lab-setup.md) | 15 min |
| 001 | [Meet Argo CD](001-meet-argocd.md) | 10 min |
| 002 | [Connect the repository](002-connect-the-repository.md) | 10 min |
| 003 | [Your first Application](003-first-application.md) | 15 min |
| 004 | [Change through Git](004-change-through-git.md) | 10 min |
| 005 | [Synced is not healthy](005-synced-is-not-healthy.md) | 10 min |

Commands run in two places:

| Tag | Where | What runs there |
|---|---|---|
| **(host)** | Your computer, in `<mount-point>/argocd-lab` | `git` only |
| **(VM)** | The lab VM, in `~/labs/01` | `kubectl` and `argocd` only |

Each exercise has: a goal, tasks, questions to answer, a hidden solution, and a cleanup step.
Try to answer the questions **before** opening the solution.
