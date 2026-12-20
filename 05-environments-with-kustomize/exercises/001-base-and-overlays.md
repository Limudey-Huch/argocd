# Exercise 001 — Base and Overlays

**Chapter:** 05 Environments with Kustomize | **Time:** ~15 min

## Goal

Write one base and two overlays for a `shop` app, and render them on the VM to see what each environment gets.

**Needs:** the `argocd-lab` repository and the read-only clone in `~/labs/03/repo` (chapter 03).

## Tasks

**1. (host)** Write the **base** — what every environment shares:

```bash
cd <mount-point>/argocd-lab
mkdir -p workloads/shop/base
cat > workloads/shop/base/deployment.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shop
spec:
  replicas: 1
  selector:
    matchLabels:
      app: shop
  template:
    metadata:
      labels:
        app: shop
    spec:
      containers:
        - name: nginx
          image: nginx:1.27
          ports:
            - containerPort: 80
EOF
cat > workloads/shop/base/service.yaml <<'EOF'
apiVersion: v1
kind: Service
metadata:
  name: shop
spec:
  selector:
    app: shop
  ports:
    - port: 80
EOF
cat > workloads/shop/base/kustomization.yaml <<'EOF'
resources:
  - deployment.yaml
  - service.yaml
EOF
```

The base has no namespace. Each environment adds its own.

**2. (host)** Write the **overlays** — only what differs per environment:

```bash
for ENV in dev staging; do
  mkdir -p workloads/shop/overlays/$ENV
  cat > workloads/shop/overlays/$ENV/namespace.yaml <<EOF
apiVersion: v1
kind: Namespace
metadata:
  name: shop-$ENV
EOF
done
cat > workloads/shop/overlays/dev/kustomization.yaml <<'EOF'
namespace: shop-dev
resources:
  - ../../base
  - namespace.yaml
images:
  - name: nginx
    newTag: "1.27"
replicas:
  - name: shop
    count: 1
EOF
cat > workloads/shop/overlays/staging/kustomization.yaml <<'EOF'
namespace: shop-staging
resources:
  - ../../base
  - namespace.yaml
images:
  - name: nginx
    newTag: "1.27"
replicas:
  - name: shop
    count: 2
EOF
git add workloads/shop
git commit -m "Add the shop app: base and dev/staging overlays"
git push
```

| Field in `kustomization.yaml` | Meaning |
|---|---|
| `resources` | The files (or folders with their own `kustomization.yaml`) to include. `../../base` pulls in the whole base |
| `namespace` | Put every namespaced object into this namespace |
| `images` | Change the tag of every container that uses `nginx` — without editing the base |
| `replicas` | Set the replica count of the Deployment `shop` |

**3. (VM)** Pull the read-only clone and render each overlay. `kubectl kustomize` prints the final YAML and changes nothing in the cluster:

```bash
git -C ~/labs/03/repo pull --quiet
cd ~/labs/03/repo/workloads/shop
kubectl kustomize overlays/dev | grep -E 'namespace:|replicas:|image:'
kubectl kustomize overlays/staging | grep -E 'namespace:|replicas:|image:'
kubectl kustomize base | grep -E 'namespace:|replicas:|image:'
```

## Questions

1. What differs between the dev and staging output? Where does each difference come from?
2. Why does the base output have no `namespace:` line?
3. The image tag is `1.27` in the base and in both overlays. Why write it in the overlays at all?

<details>
<summary>Solution</summary>

1. The namespace (`shop-dev` / `shop-staging`) and the replicas (`1` / `2`). Both come from the overlays. The image (`nginx:1.27`) and everything else come from the base.
2. The base does not say where it runs. Only an overlay — one environment — does.
3. So that each environment can move to a new version on its own. Promotion (exercise 003) is then one line in one overlay. The base stays the same.

</details>

## Cleanup

None. The files are used in the next exercises.
