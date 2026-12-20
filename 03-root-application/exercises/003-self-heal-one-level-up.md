# Exercise 003 — Self-Heal One Level Up

**Chapter:** 03 The Root Application | **Time:** ~10 min

## Goal

Break an **Application** instead of a Deployment, and see `root` repair it — the same self-heal as chapter 02, one level higher.

**Needs:** `root`, `web` and `hello` from exercise 002.

## Tasks

**1. (VM)** Turn off self-heal on `web`, live. Copy the whole block at once:

```bash
kubectl patch application web -n argocd --type merge -p '{"spec":{"syncPolicy":{"automated":{"selfHeal":false}}}}'
kubectl get application web -n argocd -o jsonpath='{.spec.syncPolicy.automated.selfHeal}{"\n"}'
sleep 10
kubectl get application web -n argocd -o jsonpath='{.spec.syncPolicy.automated.selfHeal}{"\n"}'
```

**2. (VM)** Delete the `hello` Application:

```bash
kubectl delete application hello -n argocd
kubectl get namespace hello
sleep 20
kubectl get applications -n argocd
kubectl get deploy -n hello
```

## Questions

1. In task 1, what were the two values of `selfHeal`? Who changed it back?
2. In task 2, what happened to the `hello` namespace when the Application was deleted? Did it come back?
3. Two different "layers" were repaired in this chapter and the last one. Name the layer, the Git folder, and the Application that repairs it.

<details>
<summary>Solution</summary>

1. `false`, then `true`. `root` saw that the live `web` Application differs from `control/apps/web.yaml` and applied Git again.
2. The finalizer of `hello` deleted its objects, including the namespace (`NotFound`, or `Terminating`). Then `root` created the `hello` Application again from Git, and `hello` deployed its namespace and Deployment again — with new Pods.
3.

| Layer | Folder in Git | Repaired by |
|---|---|---|
| Workloads (Deployment, Service …) | `workloads/<app>` | The app's Application (`web`, `hello`) |
| Applications | `control/apps` | `root` |

`root` itself is the only object without a parent. If it is deleted, nothing creates it again — that is the next exercise.

</details>

## Cleanup

None.
