"""Build the chapter decks.

Usage (from anywhere):  python3 tools/decks/build_decks.py [01 03 ... 13 A1 A2]
No arguments = build every deck. Decks have no speaker notes (Keynote rejects python-pptx notes).
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from deckkit import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

def out(folder, name):
    return os.path.join(ROOT, folder, name)

# ---------------------------------------------------------------- art helpers (cover right side)
def art_chain(labels, fills):
    def f(s):
        for i, (lb, fl) in enumerate(zip(labels, fills)):
            y = 1.7 + i * 1.15
            box(s, 9.2, y, 2.9, 0.7, fill=fl, t=lb, size=14, color=WHITE)
            if i < len(labels) - 1: arrow(s, 10.65, y + 0.72, 10.65, y + 1.13, color="46505F", w=1.5)
    return f

def art_hub(center, around):
    def f(s):
        box(s, 9.0, 2.45, 3.2, 2.6, fill=None, line="46505F", shape=MSO_SHAPE.OVAL)
        box(s, 9.85, 3.4, 1.5, 0.6, fill=BLUE, t=center, size=14, color=WHITE)
        pos = [(9.85, 1.95), (11.45, 4.6), (8.25, 4.6)]
        for (x, y), (lb, fl) in zip(pos, around):
            box(s, x, y, 1.5, 0.6, fill=fl, t=lb, size=13, color=WHITE)
    return f


# ================================================================ 01 Your First Application
def deck01():
    d = Deck()
    cover(d, "01", "Your First Application", "repository · Application · sync vs health",
          art_chain(["git push", "GitHub", "Argo CD", "cluster"], [ORANGE, "46505F", BLUE, BLUE_D]))

    s = d.slide(); header(s, "Architecture", "Argo CD pulls from Git, then applies")
    chain(s, ["GitHub (private)", "repo-server", "application-controller", "Kubernetes API"], 2.0,
          fills=[ORANGE_L, WHITE, BLUE_L, NAVY], size=14, h=0.9,
          subs=["read-only token", "clone + render", "compare + sync", "controllers → Pods"])
    rows(s, [["Component", "Job"],
             ["argocd-server", "UI + API — the CLI talks to it"],
             ["argocd-repo-server", "Clones Git, renders plain YAML"],
             ["argocd-application-controller", "Git vs cluster: the reconciliation loop"]],
         y=3.6, col_w=[4.2, 7.93])

    s = d.slide(); header(s, "The Application", "Four questions in one object")
    rows(s, [["Question", "Field", "Example"],
             ["Where from?", "source.repoURL + targetRevision", "argocd-lab, branch main"],
             ["What?", "source.path", "workloads/web"],
             ["Where to?", "destination.server + namespace", "this cluster, namespace web"],
             ["How to sync?", "syncPolicy", "none = manual (ch. 02: automatic)"]],
         y=1.9, col_w=[2.6, 4.9, 4.63])
    footer(s, "Watch this branch and folder, and deploy it into this cluster and namespace.", 5.6)

    s = d.slide(); header(s, "Two statuses", "Sync is not health")
    two_cards(s, {"title": "Sync", "tag": "does the cluster match Git?", "body": "Synced\nOutOfSync",
                  "foot": "compares objects with the commit", "tone": "green"},
                 {"title": "Health", "tag": "do the objects work?", "body": "Healthy · Progressing\nDegraded · Missing",
                  "foot": "reads the objects' status", "tone": "red"}, h=2.9)
    footer(s, "Synced + Degraded = the cluster has exactly what Git says — and Git is wrong. Fix Git.", 5.4)

    s = d.slide(); header(s, "A change", "Commit → push → refresh → sync")
    steps(s, [("Commit", "edit the file on the host", None),
              ("Push", "only pushed commits exist for Argo CD", ORANGE),
              ("Refresh", "read Git and compare (~3 min, or --refresh)", None),
              ("Sync", "apply the difference; history records the commit", ORANGE)])
    footer(s, "Undo is a new commit: git revert, then push.", 5.4)

    s = d.slide(); header(s, "In the lab", "What the exercises show")
    lab_cards(s, [("002 Connect", "labelled Secret", "argocd repo list → Successful", "blue"),
                  ("003 First app", "argocd app sync", "OutOfSync/Missing → Synced/Healthy", "orange"),
                  ("004 Through Git", "git push + refresh", "diff: replicas 2 → 3; history = commits", "blue"),
                  ("005 Broken tag", "git push, then git revert", "Synced + Progressing → Healthy", "orange")],
              label="RESULT")
    closing(d, "If it is not in Git, it does not exist.",
            ["Argo CD pulls with its own read-only token",
             "An Application = where from + where to + how to sync",
             "Synced ≠ Healthy — fix problems in Git"])
    d.save(out("01-first-application", "01-presentation_first-application.pptx"))

# ================================================================ 02 Sync Policies
def deck02():
    d = Deck()
    cover(d, "02", "Sync Policies", "automatic sync · self-heal · prune",
          art_hub("Argo CD", [("auto sync", ORANGE), ("self-heal", BLUE_D), ("prune", "46505F")]))

    s = d.slide(); header(s, "Two directions", "A difference has two sources")
    two_cards(s, {"title": "Git changed", "tag": "a new commit was pushed",
                  "body": "automated.enabled deploys it\nfile removed? → prune deletes it",
                  "foot": "follows Git", "tone": "blue"},
                 {"title": "Cluster changed", "tag": "kubectl scale / edit / delete",
                  "body": "selfHeal puts Git's value back\nwithin seconds",
                  "foot": "undoes live drift", "tone": "orange"}, h=2.9)
    footer(s, "Automatic sync alone does not touch a live edit: it waits for a new commit.", 5.4)

    s = d.slide(); header(s, "syncPolicy.automated", "Three switches")
    rows(s, [["Switch", "Reacts to", "Does", "Default"],
             ["enabled", "a new commit", "syncs by itself", "off"],
             ["selfHeal", "a live edit or delete", "applies Git again", "false"],
             ["prune", "object removed from Git", "deletes it", "false"]],
         y=1.9, col_w=[2.4, 3.9, 3.6, 2.23])
    footer(s, "Self-heal never deletes. Deleting is only prune — off by default, because deleting is dangerous.", 5.0)

    s = d.slide(); header(s, "What is compared", "Only the fields Git sets")
    rows(s, [["Live change", "In Git?", "With self-heal"],
             ["replicas: 8", "yes", "undone"],
             ["image nginx:1.28", "yes", "undone"],
             ["label owner=oncall", "no", "stays — not drift"],
             ["annotation on the Namespace", "no", "stays — not drift"]],
         y=1.9, col_w=[5.0, 2.5, 4.63])
    footer(s, "Same rule as kubectl apply: the file owns the fields it sets.", 5.6)

    s = d.slide(); header(s, "In the lab", "What the exercises show")
    lab_cards(s, [("001 Auto sync", "git push + refresh", "deployed by itself; live scale stays OutOfSync", "blue"),
                  ("002 Self-heal", "kubectl scale / delete", "8 → 4 in seconds; Deployment recreated", "orange"),
                  ("003 Prune", "git rm service.yaml", "stays until prune: true, then deleted", "blue"),
                  ("004 Git's fields", "set image + label", "image undone, label stays, Synced", "orange")],
              label="RESULT")
    closing(d, "With self-heal on, every change goes through Git.",
            ["enabled follows Git, not the cluster",
             "selfHeal undoes live edits; prune deletes",
             "Only fields in Git are compared"])
    d.save(out("02-sync-policies", "02-presentation_sync-policies.pptx"))

# ================================================================ 03 The Root Application
def deck03():
    d = Deck()
    cover(d, "03", "The Root Application", "app of apps · bootstrap once · rebuild from Git",
          art_chain(["root", "Applications", "workloads", "Pods"], [ORANGE, BLUE, BLUE_D, "46505F"]))

    s = d.slide(); header(s, "The gap", "The Application was still outside Git")
    two_cards(s, {"title": "Before", "tag": "kubectl apply -f web-app.yaml",
                  "body": "a file on the VM\nno review, no history\na live patch goes unnoticed",
                  "foot": "✘ the most important settings are not in Git", "tone": "red"},
                 {"title": "Now", "tag": "control/apps/web.yaml in Git",
                  "body": "deployed by root\nreviewed in a commit\nlive patch → undone",
                  "foot": "✔ an Application is desired state too", "tone": "green"}, h=2.9)

    s = d.slide(); header(s, "App of apps", "One mechanism, three layers")
    chain(s, ["root", "web", "Deployment", "Pods"], 2.0, fills=[ORANGE_L, BLUE_L, WHITE, NAVY], size=15, h=0.9,
          subs=["reads control/", "reads workloads/web", "controller", "running"])
    rows(s, [["Folder", "Contains", "Deployed by"],
             ["bootstrap/", "root", "you, once"],
             ["control/", "Applications (AppProjects in ch. 04)", "root"],
             ["workloads/<app>/", "Kubernetes objects", "the app's Application"]],
         y=3.4, col_w=[3.2, 5.4, 3.53])

    s = d.slide(); header(s, "Bootstrap", "Who creates the first Application?")
    steps(s, [("Commit root.yaml", "the file is in Git and pushed first", None),
              ("Read-only clone", "the VM fetches the exact file with Argo CD's token", None),
              ("kubectl apply, once", "the only manual step of the course", ORANGE),
              ("Only Git after", "git push → root → apps", None)])
    footer(s, "root has no parent: nothing recreates it. Its file lives outside control/.", 5.4)

    s = d.slide(); header(s, "Removing an app", "A chain of deletes")
    chain(s, ["git rm hello.yaml", "root prunes", "hello's finalizer", "ownerReferences"], 2.0,
          fills=[ORANGE_L, BLUE_L, BLUE_L, WHITE], size=14, h=0.9,
          subs=["commit", "Application hello", "Namespace, Deployment", "ReplicaSet, Pods"])
    rows(s, [["Missing piece", "Result"],
             ["prune: false on root", "the Application stays, root OutOfSync"],
             ["no finalizer on hello", "workload stays — orphans nobody manages"]],
         y=3.4, col_w=[4.2, 7.93])

    s = d.slide(); header(s, "In the lab", "What the exercises show")
    lab_cards(s, [("001 Bootstrap", "kubectl apply root", "root creates web; web deploys 4 replicas", "orange"),
                  ("002 Add", "git push", "hello appears — no kubectl", "blue"),
                  ("003 Repair", "patch / delete an App", "root undoes it in seconds", "orange"),
                  ("004 Remove", "git rm", "App and namespace gone", "blue"),
                  ("005 Rebuild", "delete root, apply", "all gone, all back from Git", "orange")],
              label="RESULT")
    closing(d, "Bootstrap once — after that, only Git.",
            ["An Application is desired state too",
             "root deploys Applications; they deploy workloads",
             "One file rebuilds every app"])
    d.save(out("03-root-application", "03-presentation_root-application.pptx"))

# ================================================================ 04 AppProjects
def deck04():
    d = Deck()
    cover(d, "04", "AppProjects", "sources · destinations · kinds",
          art_hub("web-team", [("repo", ORANGE), ("namespace", BLUE_D), ("kinds", "46505F")]))

    s = d.slide(); header(s, "The problem", "default allows everything")
    rows(s, [["Field in default", "Value", "Meaning"],
             ["sourceRepos", "*", "any repository"],
             ["destinations", "*, *", "any cluster, any namespace"],
             ["clusterResourceWhitelist", "*/*", "any ClusterRole, CRD …"]],
         y=1.9, col_w=[4.0, 2.0, 6.13])
    footer(s, "Automation says when Argo CD acts. A project says whether the action is allowed.", 5.0)

    s = d.slide(); header(s, "AppProject", "Three limits")
    chain(s, ["Git", "Application web", "Kubernetes"], 1.9, fills=[WHITE, BLUE_L, NAVY], size=15, h=0.8,
          subs=["", "project: web-team", ""])
    rows(s, [["Field", "Limits", "web-team"],
             ["sourceRepos", "repositories", "argocd-lab only"],
             ["destinations", "cluster + namespace", "in-cluster / web"],
             ["clusterResourceWhitelist", "cluster-scoped kinds (none unless listed)", "Namespace only"]],
         y=3.2, col_w=[3.6, 4.9, 3.63])

    s = d.slide(); header(s, "Where it stops", "Two checkpoints")
    two_cards(s, {"title": "Wrong destination", "tag": "Application → namespace default",
                  "body": "sync + health: Unknown\nInvalidSpecError\nnothing compared, nothing synced",
                  "foot": "stops the whole Application", "tone": "red"},
                 {"title": "Forbidden kind", "tag": "a ClusterRole in workloads/web",
                  "body": "app OutOfSync, Healthy\nClusterRole: SyncFailed\nDeployment stays Synced",
                  "foot": "stops that one resource", "tone": "orange"}, h=2.9)
    footer(s, "Look at the Application's conditions and resources — not at the Pods.", 5.4)

    s = d.slide(); header(s, "Guarding the guard", "The project is in Git too")
    rows(s, [["Change to web-team", "Result"],
             ["kubectl patch … destinations: *", "root undoes it in seconds"],
             ["commit: add web-staging", "stays — reviewed, with history"],
             ["Application switches to project: default", "only Git review stops it (CODEOWNERS on control/)"]],
         y=1.9, col_w=[5.2, 6.93])

    s = d.slide(); header(s, "In the lab", "What the exercises show")
    lab_cards(s, [("001 default", "read the project", "* everywhere", "blue"),
                  ("002 web-team", "git push", "web Synced inside the limits", "blue"),
                  ("003 Destination", "namespace: default", "InvalidSpecError", "orange"),
                  ("004 Kind", "add a ClusterRole", "SyncFailed: not permitted", "orange"),
                  ("005 Guard", "kubectl patch", "root restores it", "blue")],
              label="RESULT")
    closing(d, "The project is the boundary; Git review guards the project.",
            ["default allows everything", "Cluster-scoped kinds: denied unless listed",
             "Change policy with a commit"])
    d.save(out("04-appprojects", "04-presentation_appprojects.pptx"))

# ================================================================ 05 Environments with Kustomize
def deck05():
    d = Deck()
    cover(d, "05", "Environments with Kustomize", "base · overlays · promotion",
          art_chain(["base", "overlay dev", "overlay staging", "Applications"], ["46505F", BLUE, BLUE_D, ORANGE]))

    s = d.slide(); header(s, "Kustomize", "Write the shared part once")
    chain(s, ["base/", "overlays/dev", "kubectl kustomize", "plain YAML"], 1.9,
          fills=[WHITE, BLUE_L, ORANGE_L, NAVY], size=14, h=0.85,
          subs=["Deployment, Service", "namespace, tag, replicas", "patch, no templates", "nothing Kustomize-specific"])
    rows(s, [["In the base", "In an overlay"],
             ["Deployment, Service, ports, probes", "the namespace"],
             ["the image name", "this environment's tag"],
             ["a default replica count", "this environment's replicas"]],
         y=3.3, col_w=[6.07, 6.06])

    s = d.slide(); header(s, "In Argo CD", "One Application per environment")
    rows(s, [["Application", "path", "namespace", "renders to"],
             ["shop-dev", "workloads/shop/overlays/dev", "shop-dev", "1 × nginx:1.27"],
             ["shop-staging", "workloads/shop/overlays/staging", "shop-staging", "2 × nginx:1.27"]],
         y=1.9, col_w=[2.5, 4.9, 2.4, 2.33])
    footer(s, "kustomization.yaml in the path → Argo CD runs Kustomize (sourceType: Kustomize).", 4.2)

    s = d.slide(); header(s, "Promotion", "A version moves with a commit")
    steps(s, [("dev → 1.28", "one line in overlays/dev", BLUE),
              ("Test dev", "dev runs 1.28, staging still 1.27", None),
              ("staging → 1.28", "one line in overlays/staging", ORANGE),
              ("History", "git log overlays/staging", None)])
    footer(s, "Replicas and namespace stay per environment. Only the version moves.", 5.4)

    s = d.slide(); header(s, "One owner", "Two Applications, one object")
    two_cards(s, {"title": "shop-dev", "tag": "the first owner",
                  "body": "Synced · Healthy\nno warning\nowns the tracking annotation",
                  "foot": "looks fine", "tone": "green"},
                 {"title": "shop-dev-copy", "tag": "same path, same namespace",
                  "body": "OutOfSync\nSharedResourceWarning\nDeployment/shop is part of …",
                  "foot": "the only place you see it", "tone": "red"}, h=2.9)
    footer(s, "Fix in Git: remove the duplicate. Review rule: one path + namespace per Application.", 5.4)

    s = d.slide(); header(s, "In the lab", "What the exercises show")
    lab_cards(s, [("001 Render", "kubectl kustomize", "dev 1 replica, staging 2, same base", "blue"),
                  ("002 Two apps", "git push", "shop-dev + shop-staging, Kustomize", "blue"),
                  ("003 Promote", "newTag in staging", "dev 1.28 first, then staging", "orange"),
                  ("004 Two owners", "a copied Application", "SharedResourceWarning on the copy", "orange")],
              label="RESULT")
    closing(d, "Shared once in the base, different only in the overlay.",
            ["One Application per environment", "Promotion is a one-line commit",
             "One object, one owner"])
    d.save(out("05-environments-with-kustomize", "05-presentation_environments-with-kustomize.pptx"))

def deck06():
    d = Deck()
    cover(d, "06", "Sync Waves and Hooks", "order · smoke tests · retries",
          art_chain(["wave -1", "wave 0", "wave 1", "PostSync"], ["46505F", BLUE, BLUE_D, ORANGE]))

    s = d.slide(); header(s, "Order", "Phases, then waves, lowest first")
    chain(s, ["PreSync", "Sync", "PostSync"], 1.9,
          fills=[WHITE, BLUE_L, ORANGE_L], size=14, h=0.85,
          subs=["hooks before", "waves -1 → 0 → 1", "hooks after, all healthy"])
    rows(s, [["Wave", "Object", "Applied when"],
             ["-1", "namespace orders", "first"],
             ["0 (no annotation)", "db", "namespace is healthy"],
             ["1", "api", "db is healthy (ready)"]],
         y=3.3, col_w=[3.0, 4.5, 4.63])

    s = d.slide(); header(s, "Waves in root", "A project before its Applications")
    two_cards(s, {"title": "No wave", "tag": "chapter 05",
                  "body": "project and app in one wave\napp checked first\nproject … does not exist",
                  "foot": "recovers in a minute or two", "tone": "red"},
                 {"title": "Project wave -1", "tag": "chapter 06",
                  "body": "project created first\napp 2 s later\nno condition",
                  "foot": "one annotation", "tone": "green"}, h=2.9)
    footer(s, "Ordering is not readiness: a wave decides when an object is applied, nothing more.", 5.4)

    s = d.slide(); header(s, "Hooks", "Jobs that run at a point of the sync")
    rows(s, [["Field", "Meaning"],
             ["hook: PostSync", "run after all objects are healthy"],
             ["generateName: smoke-test-", "a new Job for every run"],
             ["hook-delete-policy: HookSucceeded", "passing runs deleted, failed runs kept"],
             ["not compared with Git", "adding a hook does not start a sync"]],
         y=1.9, col_w=[5.0, 7.13])

    s = d.slide(); header(s, "Healthy ≠ works", "targetPort 8080 in front of nginx on 80")
    two_cards(s, {"title": "Argo CD checks", "tag": "one object at a time",
                  "body": "Deployment api: Healthy\nService api: Healthy\nSynced",
                  "foot": "everything looks fine", "tone": "green"},
                 {"title": "The smoke test", "tag": "the path through them",
                  "body": "wget http://api\nConnection refused\noperation Failed",
                  "foot": "the only evidence", "tone": "red"}, h=2.9)
    footer(s, "Failed sync → retried 5 times. A fix waits: argocd app terminate-op lets it through.", 5.4)

    s = d.slide(); header(s, "In the lab", "What the exercises show")
    lab_cards(s, [("001 Waves", "namespace, db, api", "api created the second db was ready", "blue"),
                  ("002 Smoke test", "PostSync Job", "runs on sync, deleted when it passes", "blue"),
                  ("003 Broken", "targetPort 8080", "Healthy, but the test fails; revert", "orange")],
              label="RESULT")
    closing(d, "Waves give order. Hooks give proof.",
            ["The next wave waits for health", "Healthy does not mean it works",
             "A failed sync is retried — and blocks the fix"])
    d.save(out("06-sync-waves-and-hooks", "06-presentation_sync-waves-and-hooks.pptx"))

def deck07():
    d = Deck()
    cover(d, "07", "Helm and ApplicationSets", "a chart · a factory · one folder per environment",
          art_chain(["chart", "values", "ApplicationSet", "Applications"], ["46505F", BLUE, BLUE_D, ORANGE]))

    s = d.slide(); header(s, "Helm", "Templates plus values")
    chain(s, ["values.yaml", "env values.yaml", "helm template", "plain YAML"], 1.9,
          fills=[WHITE, BLUE_L, ORANGE_L, NAVY], size=14, h=0.85,
          subs=["defaults", "only the differences", "run by the repo-server", "applied by Argo CD"])
    rows(s, [["", "Kustomize", "Helm"],
             ["Input", "plain YAML", "templates with {{ }}"],
             ["Per environment", "an overlay that patches", "a values file"],
             ["Logic (required, if)", "none", "yes"]],
         y=3.3, col_w=[3.5, 4.3, 4.33])

    s = d.slide(); header(s, "No Helm release", "The Application is the release")
    two_cards(s, {"title": "helm install", "tag": "Helm owns it",
                  "body": "release Secret\nhelm list, helm upgrade\nhistory in the cluster",
                  "foot": "not used in this course", "tone": "red"},
                 {"title": "Argo CD", "tag": "Git owns it",
                  "body": "helm template only\nno release Secret\nhistory in git log",
                  "foot": "sourceType: Helm", "tone": "green"}, h=2.9)
    footer(s, "A required value fails the render: nothing is applied, not even the namespace.", 5.4)

    s = d.slide(); header(s, "ApplicationSet", "A generator plus a template")
    chain(s, ["environments/*", "generator", "template", "store-dev, store-prod"], 1.9,
          fills=[WHITE, BLUE_L, ORANGE_L, NAVY], size=14, h=0.85,
          subs=["one folder each", "git directories", "store-{{.path.basename}}", "ownerReference"])
    rows(s, [["Object", "Declared by", "Created by"],
             ["ApplicationSet store", "control/applicationsets/", "root"],
             ["Application store-dev", "ApplicationSet + folder dev", "ApplicationSet controller"],
             ["Namespace, Deployment…", "chart + dev/values.yaml", "store-dev"]],
         y=3.3, col_w=[3.8, 4.3, 4.03])

    s = d.slide(); header(s, "Hands off", "It heals, but it is not harmless")
    steps(s, [("kubectl delete app", "store-dev, by hand", ORANGE),
              ("Finalizer", "deletes namespace store-dev", None),
              ("Generated again", "within seconds", BLUE),
              ("From scratch", "new namespace, new Pods", None)])
    footer(s, "Delete the ApplicationSet and this happens to every environment at once.", 5.4)

    s = d.slide(); header(s, "In the lab", "What the exercises show")
    lab_cards(s, [("001 Chart", "Application + valuesObject", "sourceType Helm, no release Secret", "blue"),
                  ("002 AppSet", "dev and prod folders", "dev 1 eu-dev, prod 2 eu-prod", "blue"),
                  ("003 Add qa", "no region", "region is required; fixed in Git", "orange"),
                  ("004 Remove", "git rm, kubectl delete", "qa gone; dev rebuilt from scratch", "orange")],
              label="RESULT")
    closing(d, "A folder is an environment.",
            ["Helm renders, Argo CD applies", "The ApplicationSet writes the Applications",
             "Change the factory only through Git"])
    d.save(out("07-helm-and-applicationsets", "07-presentation_helm-and-applicationsets.pptx"))

def deck08():
    d = Deck()
    cover(d, "08", "Operations", "find the layer · roll back · rebuild",
          art_chain(["render", "apply", "runtime", "behavior"], ["46505F", BLUE, BLUE_D, ORANGE]))

    s = d.slide(); header(s, "The layers", "Find where it failed before you fix")
    rows(s, [["Layer", "Where you see it", "Applied?"],
             ["control", "InvalidSpecError, or no Application", "no"],
             ["render", "Unknown · ComparisonError", "nothing"],
             ["apply", "OutOfSync · failed to apply · Missing", "the other objects"],
             ["runtime", "Synced · Progressing / Degraded", "yes"],
             ["behavior", "Synced · Healthy — only a test sees it", "everything"]],
         y=1.9, col_w=[2.4, 6.6, 3.13])

    s = d.slide(); header(s, "Triage", "Read the Application first")
    steps(s, [("Exists?", "kubectl get application", BLUE),
              ("Conditions", "ComparisonError, InvalidSpec", None),
              ("Operation", "failed to apply", ORANGE),
              ("Resources", "then kubectl describe, logs", None)])
    footer(s, "A failed sync is retried. Fix in Git, then argocd app terminate-op.", 5.4)

    s = d.slide(); header(s, "Rollback", "A new commit, not a jump back")
    two_cards(s, {"title": "argocd app rollback", "tag": "with auto-sync",
                  "body": "refused:\nrollback cannot be initiated\nwhen auto-sync is enabled",
                  "foot": "Git would win anyway", "tone": "red"},
                 {"title": "git revert <bad>", "tag": "not always HEAD",
                  "body": "undoes one commit\nkeeps the good ones after it\nboth stay in git log",
                  "foot": "image 1.27, greeting hi", "tone": "green"}, h=2.9)
    footer(s, "argocd app history has one line per sync, not per commit. Git is the full record.", 5.4)

    s = d.slide(); header(s, "Who repairs what", "Self-healing is not harmless")
    rows(s, [["Deleted by hand", "Repaired by", "Cost"],
             ["Deployment change", "the Application (self-heal)", "none"],
             ["AppProject", "root", "none — back in 3 s"],
             ["Application", "root", "namespace deleted, rebuilt"],
             ["ApplicationSet", "root", "every environment rebuilt"]],
         y=1.9, col_w=[3.6, 4.6, 3.93])
    footer(s, "Remove through Git: Applications first, then root. Never empty control/.", 5.9)

    s = d.slide(); header(s, "In the lab", "What the exercises show")
    lab_cards(s, [("001 Layers", "bad YAML, then a number", "Unknown, then failed to apply", "blue"),
                  ("002 Rollback", "bad image + good change", "rollback refused; git revert <bad>", "orange"),
                  ("003 Repairs", "scale, project, app", "only the app deletion is an outage", "orange")],
              label="RESULT")
    closing(d, "If it is not in Git, it does not exist.",
            ["Find the layer, then fix it in Git", "Roll back with git revert",
             "Rebuild: Secret + root.yaml"])
    d.save(out("08-operations", "08-presentation_operations.pptx"))

ALL = {"01": deck01, "02": deck02, "03": deck03, "04": deck04, "05": deck05, "06": deck06, "07": deck07, "08": deck08}

if __name__ == "__main__":
    for k in (sys.argv[1:] or ALL):
        ALL[k](); print("built", k)
