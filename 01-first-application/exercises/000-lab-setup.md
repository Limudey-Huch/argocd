# Exercise 000 — Lab Setup

**Chapter:** 01 Your First Application | **Time:** ~15 min

## Goal

Create the private GitHub repository that Argo CD will read for the whole course, and a read-only token for Argo CD.

**Needs:** a GitHub account, Git on your computer (the host), and the lab VM.

## Tasks

**1. (host)** On GitHub, create a new **private** repository:

```text
github.com → New repository
Repository name:  argocd-lab
Visibility:       Private
Add a README:     yes        (so the repository has a main branch)
```

**2. (host)** Clone it into the course's shared folder, `<mount-point>` — the folder with the course files that your VM mounts (it contains `manifests`). Replace `<mount-point>` with that folder's path **on your host**. All Git work in this course happens in this clone, on the host:

```bash
cd <mount-point>
git clone https://github.com/<your-user>/argocd-lab.git
cd <mount-point>/argocd-lab
git log --oneline
```

**3. (host)** Create a token for Argo CD. It gets **its own** token, with read access to this one repository only:

```text
GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token
Token name:          argocd-lab-readonly
Resource owner:      <your-user>            (the account that owns argocd-lab)
Expiration:          until the end of the course
Repository access:   Only select repositories → argocd-lab
Permissions:         Repositories → Contents → Read-only
                     (Metadata → Read-only is added by GitHub. Add nothing else.)
```

Copy the token. GitHub shows it only once.

**4. (VM)** Save the token and your repository address on the VM. `read -s` hides what you paste, so the token is not shown and not saved in the shell history:

```bash
mkdir -p ~/labs
read -rsp 'Token: ' T && printf '%s' "$T" > ~/.argocd-lab-token && unset T && echo
chmod 600 ~/.argocd-lab-token
cat > ~/labs/argocd.env <<'EOF'
export GITHUB_USER=<your-user>
export REPO_URL=https://github.com/<your-user>/argocd-lab.git
EOF
```

Replace `<your-user>` with your GitHub user name in the file.

> ⚠️ `~/.argocd-lab-token` is a password. Never copy it into the repository and never commit it.

**5. (VM)** Check that the token can read the repository. `git ls-remote` only lists the branches, nothing is downloaded:

```bash
source ~/labs/argocd.env
git ls-remote "https://${GITHUB_USER}:$(cat ~/.argocd-lab-token)@github.com/${GITHUB_USER}/argocd-lab.git"
```

## Questions

1. Why does Argo CD get its own token instead of using your GitHub login?
2. Why is **Contents: Read-only** enough for Argo CD?
3. What did `git ls-remote` print? What would it print without the token?

<details>
<summary>Solution</summary>

1. Two identities, two jobs. You **write** (`git push`) with your own login. Argo CD only **reads**. With its own token you can limit it to one repository and revoke it without touching your own access.
2. Argo CD never writes to Git. It reads the files and changes the **cluster**. A token that cannot push cannot damage the repository even if it leaks.
3. One line per branch: a commit hash and `HEAD` and `refs/heads/main`. Without the token the repository is private, so GitHub asks for a password (or answers `Repository not found`).

</details>

## Cleanup

None. The repository, the token and `~/labs/argocd.env` are used in every chapter.
