# 01 — Your First Application

How Argo CD reads a private Git repository, compares it with the cluster, and deploys it through an `Application`.

**Before you start:** [chapter 00](../00-introduction/00-introduction.md) — why GitOps, and Argo CD installed ([installation guide](../installation-guide.md)).

This chapter explains. The hands-on part is in the [exercises](exercises/README.md).

---

## Goals

By the end of this chapter you can:

- Describe the parts of Argo CD and what each one does.
- Explain how Argo CD gets read access to a private repository.
- Explain the four questions an `Application` answers.
- Tell **sync status** from **health status**, and explain why an app can be `Synced` and broken.
- Describe the GitOps workflow for a change: commit → push → refresh → sync.

---

## 1. Argo CD is a Kubernetes controller

In the Kubernetes course, a controller watched objects in the API and made the cluster match them (chapter 02). Argo CD is the same idea one level up. It is installed like any app — Pods in a namespace — and it adds new kinds to the API:

| New kind | Short name | What it describes |
|---|---|---|
| `Application` | `app` | One app: "take this folder in Git and deploy it here" |
| `AppProject` | `appproj` | A policy group for Applications (chapter 04) |
| `ApplicationSet` | `appset` | A factory that creates many Applications (chapter 07) |

The parts, all in namespace `argocd`:

```text
              you (UI / argocd CLI)
                       │
                       ▼
               ┌───────────────┐
               │ argocd-server │  UI + API, login
               └───────┬───────┘
                       │
   GitHub ◄── clone ───┤
     ▲        ┌────────┴──────────┐
     │        │ argocd-repo-server│  clones Git, renders plain YAML
     │        └────────┬──────────┘
     │                 │ rendered manifests
     │        ┌────────┴──────────────────────┐
     │        │ argocd-application-controller │  compares Git with the cluster, syncs
     │        └────────┬──────────────────────┘
     │                 │ apply
     │                 ▼
     │          Kubernetes API ──► Deployments, Services, …
     │
 read-only token (Secret in argocd)
```

| Component | Kind | Job |
|---|---|---|
| `argocd-server` | Deployment | The UI and the API. The CLI talks to it |
| `argocd-repo-server` | Deployment | Clones the repository and renders YAML (plain files, Kustomize, Helm) |
| `argocd-application-controller` | StatefulSet | The reconciliation loop: Git vs cluster, and sync |
| `argocd-redis` | Deployment | Cache |
| `argocd-applicationset-controller` | Deployment | Creates Applications from an `ApplicationSet` |
| `argocd-dex-server` | Deployment | Login with external accounts (not used in the lab) |
| `argocd-notifications-controller` | Deployment | Sends notifications (not used in the lab) |

> Argo CD **pulls**. Nothing outside the cluster pushes into it. A CI system never needs cluster credentials — it only needs to change Git.

---

## 2. One repository, two identities

```text
you      ──(write: git push, your login)────►  GitHub  ◄──(read only, token)──  Argo CD
(host)                                        argocd-lab                       (in the VM)
```

- **You** work on the host, in a clone of `argocd-lab`. A change becomes desired state only when it is **pushed**. A local commit is invisible to Argo CD.
- **Argo CD** never sees your laptop or the VM's disk. It clones the repository from GitHub over the network.
- The repository is **private**, so Argo CD needs its own credential: a fine-grained token with **Contents: Read-only** on this one repository. It cannot push, and it can be revoked without touching your own access.

### How Argo CD gets the token

A repository is registered with an ordinary Secret in namespace `argocd`, marked with a label:

```yaml
metadata:
  labels:
    argocd.argoproj.io/secret-type: repository
stringData:
  type: git
  url: https://github.com/<your-user>/argocd-lab.git
  username: <your-user>
  password: <token>
```

Argo CD watches for Secrets with that label. `argocd repo add` and the UI's **Connect repo** button only create this same Secret. The `url` must match the Application's `repoURL` exactly, or Argo CD will not use the credential.

> The Secret holds a password. Keep the file outside the Git repository and never commit it.

---

## 3. The Application

An `Application` answers four questions:

| Question | Field | Example |
|---|---|---|
| Where from? | `spec.source.repoURL` + `targetRevision` | `argocd-lab`, branch `main` |
| What? | `spec.source.path` | `workloads/web` — every YAML file in the folder |
| Where to? | `spec.destination.server` + `namespace` | this cluster, namespace `web` |
| How to sync? | `spec.syncPolicy` | missing = manual (this chapter); automatic in chapter 02 |

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: web
  namespace: argocd                       # Applications live with Argo CD
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: default
  source:
    repoURL: https://github.com/<your-user>/argocd-lab.git
    targetRevision: main
    path: workloads/web
  destination:
    server: https://kubernetes.default.svc  # the cluster Argo CD runs in
    namespace: web
```

Read it as one sentence: **watch this branch and folder, and deploy it into this cluster and namespace.**

| Detail | Why it matters |
|---|---|
| `metadata.namespace: argocd` | The Application object itself lives with Argo CD. The app's objects go to the destination |
| `destination.namespace` | Used for objects that do not set their own namespace. It does not create the namespace — in our repo, Git has a `Namespace` file |
| The finalizer | Deleting the Application also deletes the objects it deployed. Without it, the objects stay in the cluster, unmanaged |
| `project: default` | The built-in project allows any repository and any destination. Chapter 04 adds limits |

In this chapter the Application is applied with `kubectl`. Who manages the Application object itself is the topic of chapter 03.

---

## 4. Sync status and health status

Argo CD shows two independent statuses. They answer different questions:

| Status | Question | Values |
|---|---|---|
| **Sync** | Does the cluster match Git? | `Synced`, `OutOfSync` |
| **Health** | Do the objects work? | `Healthy`, `Progressing`, `Degraded`, `Missing`, `Suspended` |

Health comes from the objects' `status` (chapter 05 of the Kubernetes course): a Deployment is `Healthy` when its Pods are available, `Progressing` during a rollout, and `Degraded` when the rollout passed its deadline.

All combinations are possible:

| Sync | Health | What it means | Example |
|---|---|---|---|
| `OutOfSync` | `Missing` | Git has objects the cluster does not have | A new Application before its first sync |
| `Synced` | `Healthy` | The cluster matches Git, and it works | The normal state |
| `OutOfSync` | `Healthy` | It works, but it differs from Git | A new commit not synced yet, or a live edit |
| `Synced` | `Progressing` / `Degraded` | The cluster matches Git exactly — and Git is wrong | A broken image tag was committed |

> `Synced` proves the cluster has what Git says. It does not prove that what Git says is correct. When the app is broken and `Synced`, fix **Git**.

---

## 5. A change, the GitOps way

```text
 host                         GitHub                    VM / cluster
 ────                         ──────                    ────────────
 edit file
 git commit
 git push  ─────────────────►  new commit
                                   │
                                   │  refresh (timer ~3 min, or --refresh)
                                   ▼
                         Argo CD reads Git, compares  →  OutOfSync
                                   │
                                   │  sync (manual here, automatic in chapter 02)
                                   ▼
                         Argo CD applies the difference  →  Synced
                                   │
                                   ▼
                         Kubernetes controllers  →  Pods change
```

Two separate steps:

| Step | What happens | Triggered by |
|---|---|---|
| **Refresh** | Read Git, render, compare with the cluster. Changes nothing | A timer (about every 3 minutes), `--refresh`, the UI button, or a webhook from GitHub |
| **Sync** | Read the newest commit of the branch, and apply it to the cluster | You (manual), or Argo CD itself with an automatic `syncPolicy` |

Every sync is recorded in the Application's **history** with the Git commit it deployed. "What is running?" has one answer: a commit hash.

### Undo is a new commit

To undo a bad change, `git revert` it and push. The history keeps both the mistake and the fix. Do not fix it with `kubectl` — the cluster would differ from Git, and the next sync would bring the mistake back. Rollback in depth is in chapter 08.

---

## Summary

- Argo CD is a controller in namespace `argocd`. It adds `Application`, `AppProject` and `ApplicationSet` to the API.
- It **pulls** from Git. You push with your login; Argo CD reads with its own read-only token, registered as a labelled Secret.
- An `Application` says where from (repo, branch, path), where to (cluster, namespace) and how to sync.
- **Sync** = matches Git. **Health** = works. They are independent; `Synced` and broken means Git is wrong.
- A change is commit → push → refresh → sync. History is the list of deployed commits; undo with `git revert`.

### Check yourself

1. Which component clones the repository, and which one compares it with the cluster?
2. You committed a change but Argo CD shows nothing new after 10 minutes. What did you forget?
3. Why does Argo CD get a separate read-only token?
4. What do `OutOfSync` + `Healthy` mean? And `Synced` + `Degraded`?
5. What is the difference between a refresh and a sync?

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `authentication required` / `repository not found` | No repository Secret, wrong token, or the `url` differs from `repoURL` | `argocd repo list`; compare the two URLs character by character |
| `argocd repo list` is empty | The Secret is missing the `secret-type: repository` label, or is not in `argocd` | Fix the label and namespace, then apply again |
| `app path does not exist` | Wrong `path`, or the folder was not pushed | `git ls-tree -r --name-only origin/main` on the host |
| Pushed, but still `Synced` with the old version | Argo CD has not refreshed yet | `argocd app get <app> --refresh` |
| Sync status `Unknown`, condition `ComparisonError` … `no such host` | Argo CD could not reach GitHub (DNS or network, often for a moment) | `argocd app get <app> --refresh`; if it comes back, do the DNS step in the [installation guide](../installation-guide.md) |
| `OutOfSync` and nothing changes | Manual sync policy | `argocd app sync <app>` |
| `Synced` but `Progressing` / `Degraded` | The commit is wrong (bad image, bad probe) | Look at the Pods; fix in Git with a new commit |
| Deleting the Application hangs | The finalizer is waiting for resources to be deleted | `kubectl get application <app> -n argocd -o yaml` and read `status.conditions` |

---

## Exercises

From an empty repository to a synced app, changed only through Git: [exercises/](exercises/README.md)

---

## Further reading

- [Argo CD — Core concepts](https://argo-cd.readthedocs.io/en/stable/core_concepts/)
- [Argo CD — Architecture](https://argo-cd.readthedocs.io/en/stable/operator-manual/architecture/)
- [Argo CD — Declarative setup (Applications and repository Secrets)](https://argo-cd.readthedocs.io/en/stable/operator-manual/declarative-setup/)
- [Argo CD — Resource health](https://argo-cd.readthedocs.io/en/stable/operator-manual/health/)
- [GitHub — Fine-grained personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)
