# Exercise 004 — Fields Git Does Not Set

**Chapter:** 02 Sync Policies | **Time:** ~10 min

## Goal

See exactly what self-heal compares: only the fields that Git sets. A live change to any other field stays.

**Needs:** the `web` app from exercise 003 (automatic sync, self-heal and prune on).

## Tasks

**1. (VM)** Two live edits: one field that Git sets (the image), one that Git does not set (a label):

```bash
kubectl set image deployment/web -n web nginx=nginx:1.28
kubectl label deployment web -n web owner=oncall
sleep 10
kubectl get deployment web -n web -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
kubectl get deployment web -n web --show-labels
kubectl get application web -n argocd
```

**2. (VM)** One more field Git does not set: an annotation on the `web` Namespace (the Namespace itself is in Git):

```bash
kubectl annotate namespace web team=platform
sleep 10
kubectl get namespace web -o jsonpath='{.metadata.annotations.team}{"\n"}'
```

## Questions

1. Which of the two edits in task 1 survived?
2. Was the app `Synced`, even with the new label?
3. Why does Argo CD leave the label and the annotation alone?
4. In the Kubernetes course, which command behaved the same way (chapter 04)?

<details>
<summary>Solution</summary>

1. The label (`owner=oncall`). The image went back to `nginx:1.27` within seconds, because Git sets it.
2. Yes, `Synced`. Argo CD compares the fields that Git sets. A field that Git does not mention is not drift.
3. Other controllers and people add fields all the time — labels, annotations, `status`, defaults. If Argo CD treated every extra field as drift, nothing would ever be `Synced`. It owns the fields in the Git file, and nothing else.
4. `kubectl apply` (exercise 004 of chapter 04): `apply` reset `replicas` from the file but kept the live `owner=oncall` label. Argo CD applies the same way.

</details>

## Cleanup

Delete the Application (its finalizer deletes the app's objects), then put the Service back in Git for the next chapters:

```bash
cd ~/labs/02
kubectl delete -f web-app.yaml
kubectl get namespace web
```

```bash
cd <mount-point>/argocd-lab
git log --oneline -1
git revert --no-edit HEAD
git push
ls workloads/web
```

The newest commit must be `Remove the web Service` — that is the one `git revert HEAD` undoes.
