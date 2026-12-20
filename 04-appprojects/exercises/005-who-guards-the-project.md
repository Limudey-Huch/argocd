# Exercise 005 — Who Guards the Project

**Chapter:** 04 AppProjects | **Time:** ~10 min

## Goal

Try to open the project live, and see `root` close it again. Then open it the right way — through Git.

**Needs:** the `web-team` project from exercise 002.

## Tasks

**1. (VM)** Allow every namespace, live. Copy the whole block at once:

```bash
kubectl patch appproject web-team -n argocd --type merge -p '{"spec":{"destinations":[{"server":"*","namespace":"*"}]}}'
kubectl get appproject web-team -n argocd -o jsonpath='{.spec.destinations}{"\n"}'
sleep 10
kubectl get appproject web-team -n argocd -o jsonpath='{.spec.destinations}{"\n"}'
```

**2. (host)** Change the policy the right way: allow namespace `web-staging` too, in Git. Write the file again with one more destination:

```bash
cd <mount-point>/argocd-lab
cat > control/projects/web-team.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: web-team
  namespace: argocd
spec:
  description: Apps of the web team
  sourceRepos:
    - $(git remote get-url origin)
  destinations:
    - server: https://kubernetes.default.svc
      namespace: web
    - server: https://kubernetes.default.svc
      namespace: web-staging
  clusterResourceWhitelist:
    - group: ""
      kind: Namespace
EOF
git diff
git commit -am "Allow web-team to deploy to web-staging"
git push
```

**3. (VM)** Refresh `root` and read the project:

```bash
argocd app get root --refresh > /dev/null
sleep 10
argocd proj get web-team | grep -A3 Destinations
```

## Questions

1. What were the two values in task 1? Who changed it back?
2. Which change to the project stayed, and why?
3. A developer can edit `control/apps/web.yaml`. What stops them from writing `project: default` and escaping `web-team`?

<details>
<summary>Solution</summary>

1. `[{"namespace":"*","server":"*"}]`, then the destination list from Git. `root` self-healed the AppProject, the same way it self-heals Applications (chapter 03).
2. The change in Git — `web-staging` is now allowed. A policy change is a commit: reviewed, with history. A live change is undone.
3. In this lab, nothing — `default` allows everything, and `root` would apply the change. In a real setup, `control/` is reviewed by the platform team (for example with GitHub CODEOWNERS), and `default` is restricted so it allows nothing. The project only protects you if the files that choose and define projects are protected too.

</details>

## Cleanup

None. Keep the project and `web` in it for the next chapters.
