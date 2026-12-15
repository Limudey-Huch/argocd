# Exercise 002 — Connect the Repository

**Chapter:** 01 Your First Application | **Time:** ~10 min

## Goal

Give Argo CD the token, as a Kubernetes Secret, and see it connect to your private repository.

**Needs:** the `argocd-lab` lab from exercise 000, and the CLI login from exercise 001.

## Tasks

**1. (VM)** Write the Secret. The heredoc has no quotes around `EOF`, so the shell fills in your URL and the token:

```bash
mkdir -p ~/labs/01 && cd ~/labs/01
source ~/labs/argocd.env
cat > repo-secret.yaml <<EOF
apiVersion: v1
kind: Secret
metadata:
  name: argocd-lab-repo
  namespace: argocd
  labels:
    argocd.argoproj.io/secret-type: repository
stringData:
  type: git
  url: ${REPO_URL}
  username: ${GITHUB_USER}
  password: $(cat ~/.argocd-lab-token)
EOF
chmod 600 repo-secret.yaml
```

> ⚠️ `repo-secret.yaml` contains the token. Keep it in `~/labs`, never in the Git repository.

| Field | Meaning |
|---|---|
| `namespace: argocd` | Argo CD reads repository Secrets only from its own namespace |
| label `argocd.argoproj.io/secret-type: repository` | Marks the Secret as a repository. Without it Argo CD ignores the Secret |
| `type: git` | The repository is Git (the other option is a Helm chart repository) |
| `url` | Must match `repoURL` in the Applications **exactly** |
| `username` / `password` | The token. For a GitHub token the user name only has to be non-empty |

**2. (VM)** Apply it and ask Argo CD about the repository:

```bash
kubectl apply -f repo-secret.yaml
argocd repo list
```

**3. (host)** In the UI, open **Settings → Repositories**. Look at the connection status.

## Questions

1. What did `argocd repo list` show in the `STATUS` column?
2. You never ran `argocd repo add`. How did Argo CD learn about the repository?
3. What would happen if the label was missing?

<details>
<summary>Solution</summary>

1. `Successful`. Argo CD used the token to reach the private repository.
2. It watches its namespace for Secrets with the `secret-type: repository` label. Any Secret with that label is a repository, whoever created it. `argocd repo add` only creates the same kind of Secret for you.
3. The Secret would be an ordinary Secret. `argocd repo list` would be empty, and an Application pointing at the private repository would fail with `authentication required`.

</details>

## Cleanup

None. Keep the Secret for the whole course.
