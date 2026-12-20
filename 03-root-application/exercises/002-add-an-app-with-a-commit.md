# Exercise 002 — Add an App with a Commit

**Chapter:** 03 The Root Application | **Time:** ~10 min

## Goal

Add a whole new app — its workload **and** its Application — with one commit, and no `kubectl` at all.

**Needs:** `root` and `web` from exercise 001.

## Tasks

**1. (host)** Add the workload of a second app, `hello`:

```bash
cd <mount-point>/argocd-lab
mkdir -p workloads/hello
cat > workloads/hello/hello.yaml <<'EOF'
apiVersion: v1
kind: Namespace
metadata:
  name: hello
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hello
  namespace: hello
spec:
  replicas: 1
  selector:
    matchLabels:
      app: hello
  template:
    metadata:
      labels:
        app: hello
    spec:
      containers:
        - name: nginx
          image: nginx:1.27
EOF
```

**2. (host)** Add its Application by copying `web.yaml` and changing the names. Then commit both and push:

```bash
sed 's/web/hello/g' control/apps/web.yaml > control/apps/hello.yaml
grep -E 'name:|path:|namespace:' control/apps/hello.yaml
git add workloads/hello control/apps/hello.yaml
git commit -m "Add the hello app"
git push
```

**3. (VM)** Refresh `root` — not `hello`, which does not exist yet — and look:

```bash
argocd app get root --refresh > /dev/null
sleep 20
kubectl get applications -n argocd
kubectl get deploy -n hello
```

## Questions

1. Which commands did you run against the cluster to create `hello`?
2. Why did you refresh `root` and not `hello`?
3. Who reviews a new app now?

<details>
<summary>Solution</summary>

1. Only a refresh, to skip the ~3 minute wait. No `kubectl apply`. `root` saw `control/apps/hello.yaml`, created the `hello` Application, and `hello` deployed its workload.
2. Before the refresh there was no `hello` Application to refresh. The new file is in `control/`, which `root` reads.
3. Whoever reviews the commit — usually a pull request. Adding an app, changing where it deploys or its sync policy are all changes to files in Git, with history.

</details>

## Cleanup

None. Exercise 004 removes `hello` — through Git.
