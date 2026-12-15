# 00 — Introduction to GitOps and Argo CD

Why "the right YAML was applied once" is not enough, and how Git plus a controller keeps the cluster matching the reviewed files.

**Before you start:** the Kubernetes course — manifests and `kubectl apply` (chapter 04), the reconciliation loop (chapter 02), and desired vs actual state (chapter 05).

---

## 1. Where we are coming from

In the Kubernetes course you wrote YAML and sent it to the API. Kubernetes controllers then kept the cluster matching it:

```text
YAML ──► kubectl apply ──► Kubernetes API ──► controllers ──► running Pods
```

That loop protects the **live** desired state — the objects stored in the API. If a Pod dies, the ReplicaSet makes a new one.

But it cannot answer a different question:

> The correct YAML was applied yesterday. What guarantees that the cluster still matches it today?

### Questions `kubectl apply` alone does not answer

| Problem | What happens with plain `kubectl apply` |
|---|---|
| Someone ran `kubectl scale` or `kubectl edit` in an emergency | The cluster now differs from the file. Nobody notices until the next apply silently undoes it (chapter 04 — drift) |
| "What version is running in production?" | You have to look at the cluster. The files may say something else |
| Who changed what, and when? | Shell history on someone's laptop |
| Who is allowed to deploy? | Anyone with a kubeconfig. The CI system needs cluster credentials too |
| The cluster is lost | Rebuild it from… which files? Which version of them? |
| Undo a bad release | `kubectl rollout undo` — and now the cluster differs from the files again |

```text
declared desired state (files)  ≠  live desired state (API)
                         ▲
                         └── drift
```

---

## 2. What GitOps is

> **GitOps:** the desired state of the system is kept in **Git**, and a **controller** in the cluster continuously makes the cluster match it.

Four principles:

| Principle | Meaning |
|---|---|
| **Declarative** | The system is described as files (YAML), not as commands |
| **Versioned** | The files live in Git: every change is a commit, with an author, a time and a review |
| **Pulled automatically** | An agent inside the cluster pulls from Git. Nobody pushes into the cluster |
| **Continuously reconciled** | The agent keeps comparing Git with the cluster and fixes the difference |

This is the reconciliation loop from the Kubernetes course, one level up:

```text
                    Kubernetes course                     This course
                    ─────────────────                     ───────────
 desired state      object in the API (etcd)              files in Git
 actual state       Pods, ReplicaSets …                   objects in the API
 controller         Deployment / ReplicaSet controller    Argo CD
 loop               observe → compare → act               observe → compare → act
```

Both loops run at the same time: Argo CD keeps the API matching Git, and Kubernetes keeps the Pods matching the API.

---

## 3. The workflow changes

```text
Before:   engineer ──► kubectl apply ──────────────────────────► Kubernetes API

GitOps:   engineer ──► git push ──► Git ◄── pull ── Argo CD ──► Kubernetes API
                                    ▲                (in the cluster)
                               review, history
```

| | Before | With GitOps |
|---|---|---|
| How you deploy | `kubectl apply` | `git push` |
| Who touches the cluster | People and CI, with credentials | Only Argo CD, from inside the cluster |
| Record of changes | Shell history | `git log` |
| A live edit | Stays until someone overwrites it | Detected (`OutOfSync`), and optionally undone |
| Rollback | `kubectl rollout undo` | `git revert` — a new commit |
| Rebuild a cluster | Hope you have the right files | Point Argo CD at the repository |

> The rule of this course: **if it is not in Git, it does not exist.** `kubectl` is for looking. Changes go through Git. The few exceptions — installing Argo CD and the very first object — are named when they happen.

---

## 4. Argo CD

Argo CD is an open-source GitOps controller for Kubernetes (a CNCF graduated project). It is installed into the cluster like any app, and adds new resource kinds to the API:

| Kind | Meaning | Chapter |
|---|---|---|
| `Application` | "Deploy this folder in Git into this namespace" | 01 |
| `AppProject` | Which repositories and destinations an Application may use | 04 |
| `ApplicationSet` | A factory that generates many Applications | 07 |

It gives you a UI, a CLI (`argocd`) and an API, but everything it does is driven by these objects — which themselves are YAML in Git.

Other GitOps tools exist (Flux is the best known). The ideas in this course apply to all of them.

---

## 5. Our lab

```text
┌──────────────── host (your computer) ────────────────┐
│                                                      │
│  <mount-point>/argocd-lab ── git push ──┐            │
│   browser ── https://<vm-ip>:31443 ─┐   │            │
└─────────────────────────────────────┼───┼────────────┘
                                      │   ▼
                                      │  GitHub: argocd-lab (private)
                                      │   ▲
┌──────────────── lab VM ─────────────┼───┼────────────┐
│                                     ▼   │ read-only  │
│   kubectl, argocd CLI         argocd namespace       │
│                               (server, repo-server,  │
│                                controller, …)        │
│                                     │                │
│                                     ▼                │
│                               your app namespaces    │
└──────────────────────────────────────────────────────┘
```

| Where | What runs there |
|---|---|
| **host** | `git` only — your clone of the private repository `argocd-lab` |
| **VM** | `kubectl` and `argocd` — the same single-node cluster from the Kubernetes course |
| **GitHub** | The source of truth. Argo CD reads it with its own read-only token |

Install Argo CD with the [installation guide](../installation-guide.md) before chapter 01.

---

## 6. Course map

| # | Chapter | New question |
|---|---|---|
| 01 | [Your first Application](../01-first-application/01-first-application.md) | How does Argo CD read Git and deploy it? |
| 02 | [Sync policies](../02-sync-policies/02-sync-policies.md) | When does Argo CD repair drift, and when does it delete? |
| 03 | [The root Application](../03-root-application/03-root-application.md) | Who creates the Applications? Bootstrap once, then only Git |
| 04 | [AppProjects](../04-appprojects/04-appprojects.md) | What is an Application allowed to deploy, and where? |
| 05 | [Environments with Kustomize](../05-environments-with-kustomize/05-environments-with-kustomize.md) | One base, several environments, promotion through Git |
| 06 | [Sync waves and hooks](../06-sync-waves-and-hooks/06-sync-waves-and-hooks.md) | Ordering, and checks before and after a sync |
| 07 | [Helm and ApplicationSets](../07-helm-and-applicationsets/07-helm-and-applicationsets.md) | Generating a fleet of Applications from Git |
| 08 | [Operations](../08-operations/08-operations.md) | Finding the failing layer, rollback, rebuilding from Git |

---

## 7. Key terms

| Term | Meaning |
|---|---|
| GitOps | Desired state in Git, reconciled into the cluster by a controller |
| Source of truth | The one place that defines what should run: the Git repository |
| Drift | A difference between Git and the live cluster |
| Sync | Make the cluster match Git |
| Refresh | Read Git and compare, without changing anything |
| Pull model | The agent in the cluster fetches changes; nothing pushes into the cluster |

---

## 8. Further reading

- [OpenGitOps principles](https://opengitops.dev/)
- [Argo CD documentation](https://argo-cd.readthedocs.io/en/stable/)
- [Argo CD — Core concepts](https://argo-cd.readthedocs.io/en/stable/core_concepts/)
