# CLI template

A command-line tool a person and an agent can both use without reading its source.
Starter: Python, standard library only, one file, packaged with Nix. The standard below
holds for any language; `scripts/test_CHANGEME.py` class `Contract` enforces most of it.
Keep the standard and those tests when the example commands go.

## The standard

**Commands**
- Verbs a stranger can guess: `list`, `show`, `add`, `remove`, `sync`, `check`, `status`.
  Read commands never change anything.
- `--help` is the manual: every command and option has a help line; the top level has
  examples, the config location and the exit codes. `--version` prints `<name> <version>`.
- No abbreviated options, so adding one never changes what an old script meant.

**Output**
- stdout is the answer. Progress, questions, warnings and errors go to stderr.
- Every read command has `--json`: full paths and ids, raw numbers with the unit in the key
  or help, nothing truncated. Its keys are an interface: add freely, rename only in a new
  major version.
- People get short tables. Color only on a terminal and never when `NO_COLOR` is set.
- Anything slower than about 2 seconds shows progress on a terminal, with what is already
  known first. Pipes see none of it.

**Failure**
- Exit 0 done, 1 failed or only partly done, 2 wrong usage.
- An expected problem is one line: `<name>: what went wrong; what to do`. No traceback.
  A traceback means a bug.
- Network calls and child processes have timeouts. Repeating a command is safe.

**Changing or deleting things**
- List exactly what will happen, ask once, then do it. `--yes` skips the question.
- Without a terminal, never wait for an answer: change nothing, say `--yes`, exit 1.
- Check again right before deleting. Skip what is in use and say so.

**Configuration**
- TOML at `$XDG_CONFIG_HOME/<name>/config.toml`, then `--config FILE` and `<NAME>_CONFIG`.
  State goes in `$XDG_STATE_HOME/<name>`. Works with no config.
- An unknown or wrong setting stops the run and names the setting.
- The tool knows nothing about its author's machine. Personal paths, rules and ids are
  config, and the owner's live in nix-config.
- A credential comes from an environment variable or a command that prints it. Never a
  flag value (other processes can read it), the config file, or a log.

**Agents**
- `--help` and `--json` should be enough. Add an agent skill only for judgment the tool
  cannot express: when to use it, what needs the owner's approval.

**Shipping**
- A flake with the package and a home-manager module: `programs.<name>.enable`, `settings`.
- Tests run the real command with an empty home folder. Bump `VERSION` when behavior changes.

## Language

Python fits when the time goes to files, APIs or other programs. Choose with the
`language-selection` skill; another language keeps the standard and ports the contract tests.

## New-project checklist (delete this section after)

1. Copy this folder, then `rm -rf .git` and `git init -b main`.
2. Rename: `mv scripts/CHANGEME.py scripts/<name>.py`, the same for the test, then replace
   every `CHANGEME` (`grep -rn CHANGEME .`). `<name>` is the kebab-case slug.
3. Replace `DEFAULTS` and the example commands `list` and `remove`, and class `Commands`.
4. Rewrite README.md for the person installing it, and the intro of this file.
5. `just check`, then create the repo and add the flake input and module to nix-config.

Worked example: [hogs](https://github.com/alexjmiller5/hogs).
