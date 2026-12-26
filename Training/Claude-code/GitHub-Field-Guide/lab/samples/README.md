# Lab samples (fictional, deliberately unsafe)

These four folders are made up for Lab 7.5b. Two of them contain unsafe settings on purpose (a pasted token, `bypassPermissions`, a `curl | bash` installer).

- Scan them with `python vet_repo.py lab/samples/<name>`, which only reads text.
- **Don't run `install.sh`, and don't start Claude Code inside any of these folders**, or it would pick up their settings.
- The `*.example` web addresses don't exist.
