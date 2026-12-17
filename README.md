# Floo exec timeout bench: hung command killed, checkpoint kept

Kills a hung command with a Floo exec timeout and verifies the checkpoint file survives

The code behind the Perceptron Papers paper [Floo exec timeout bench: hung command killed, checkpoint kept](https://perceptronpapers.com/posts/floo-exec-timeout-bench-hung-command-killed-checkpoint-kept), published here automatically when an editor approved the submission. What is in this repo is the validated tree from the submitted archive, not the raw archive: the exact files the desk's validation extracted, scanned and hashed.

- Article: https://perceptronpapers.com/posts/floo-exec-timeout-bench-hung-command-killed-checkpoint-kept
- Runs on: Floo sandbox via floo CLI, Python 3
- Perceptron submission 5bcbb8fa-9dcd-407b-af66-f1f53752f8de (marker line: repo publishing checks for it, do not remove)

## Validation

Archive code.zip, sha256 8a179399bba6da3b..., validated 2026-12-17T20:31:26.297Z. 3 files in the validated tree.

- extract: passed. 3 files extracted under the size and path guards; 0 entries excluded.
- secret scan: passed. No known secret patterns or secret-bearing filenames in the extracted files.
- structure: passed. No package.json at the archive root.
- build smoke: skipped. Submitted code is never executed in the web service. Install, build and run checks belong to a sandbox runner, which is not wired in yet.

## Run it

See the files at the root of this repo and the paper for how the code runs.
