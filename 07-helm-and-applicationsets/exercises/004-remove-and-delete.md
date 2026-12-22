# Exercise 004 — Remove and Delete

**Chapter:** 07 Helm and ApplicationSets | **Time:** ~10 min

## Goal

Remove `qa` the GitOps way, then see what a live `kubectl delete` of a generated Application costs — even though it comes back.

**Needs:** `store-dev`, `store-prod` and `store-qa` from exercise 003.

## Tasks

**1. (host)** Remove the folder:

```bash
cd <mount-point>/argocd-lab
git rm -r workloads/store/environments/qa
git commit -m "Remove qa"
git push
```

**2. (VM)** Refresh the ApplicationSet and watch `store-qa` and its namespace:

```bash
kubectl annotate applicationset store -n argocd argocd.argoproj.io/application-set-refresh=true --overwrite
sleep 40
kubectl get applications -n argocd
kubectl get namespace store-qa
```

**3. (VM)** Now the mistake: delete `store-dev` live. Note the namespace's age before and after. Copy the whole block at once:

```bash
kubectl get namespace store-dev
kubectl delete application store-dev -n argocd --wait=false
sleep 5
kubectl get namespace store-dev
sleep 10
kubectl get applications -n argocd
kubectl get namespace store-dev
```

## Questions

1. What removed `store-qa`, and what removed its namespace?
2. What happened to `store-dev` and its namespace in task 3?
3. The Application came back. Why was this still an outage?
4. What would `kubectl delete applicationset store` do?

<details>
<summary>Solution</summary>

1. The folder was gone, so the generator stopped producing `store-qa`, and the ApplicationSet deleted it. Its finalizer then deleted everything it tracked — including the namespace, which the chart renders. Both were `NotFound` within about 40 seconds.
2. The namespace went to `Terminating`. A few seconds later `store-dev` was back, `Synced` `Healthy`, and the namespace was `Active` again — but a few seconds old.
3. The finalizer did its job: deleting the Application deleted its namespace, Deployment and Pods. The ApplicationSet then generated a new Application, which deployed everything from scratch. Self-healing, but every Pod was new, and anything stored in the namespace was lost.
4. The same for **every** environment at once. The generated Applications are owned by the ApplicationSet, so Kubernetes deletes them with it, and their finalizers delete their namespaces. In the test run `root` recreated the ApplicationSet within 3 seconds, and `store-dev`, `store-prod` and `store-qa` were all rebuilt with new namespaces. Change an ApplicationSet only through Git.

</details>

## Cleanup

Remove the ApplicationSet first — that removes every generated Application and namespace — then the project in a second commit.

**(host)**

```bash
cd <mount-point>/argocd-lab
git rm control/applicationsets/store.yaml
git commit -m "Remove the store ApplicationSet"
git push
```

**(VM)**

```bash
argocd app get root --refresh > /dev/null
sleep 40
kubectl get applicationsets,applications -n argocd
kubectl get namespace store-dev store-prod
```

**(host)** When both namespaces are gone (`NotFound`):

```bash
git rm control/projects/store-team.yaml
git commit -m "Remove the store-team project"
git push
```

Keep `workloads/store` in the repository.
