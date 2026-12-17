test:
    python3 -B scripts/test_CHANGEME.py

check: test
    nix flake check

run *args:
    python3 -B scripts/CHANGEME.py {{args}}
