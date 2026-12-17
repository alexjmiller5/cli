# CLI template

Starting point for a command-line tool that people and coding agents can both use:
guessable commands, `--json`, clear errors, safe deletes, config outside the code, a Nix
package with a home-manager module, and contract tests that hold new commands to the same
standard.

Use it as a GitHub template, then follow the checklist in [AGENTS.md](AGENTS.md). The
standard itself is there too.

```sh
just test
just run list --json
```
