# Git LFS

Model files (STEP, STL, GLB, and Plasticity exports) are binary or large and change wholesale on every edit. Git LFS keeps them out of the normal git history so the repository stays quick to clone. Renders (PNG) stay in normal git so they show inline in pull requests.

The rules are in `.gitattributes`:

```
*.step *.stp *.stl *.glb *.3dm *.obj *.plasticity  -> LFS
```

## Status

**On.** Git LFS has been active since 30 Nov 2026. The rules in `.gitattributes` send STEP, STL, GLB, 3DM, OBJ and Plasticity files to LFS. Renders (PNG) stay in normal git so they show inline in pull requests. Install git-lfs and run `git lfs install` once per clone so your checkout gets the real files.

## Switching LFS on

Either way, do it before the first real piece (B5b) lands.

**Option 1, let the agents do it.** Add `lfs.github.com` to the allowed domains of the project's cloud environment (Project settings, Cloud environment). Tell the agent; it uncomments the rules and converts the files in a pull request.

**Option 2, do it on your machine.** In a terminal, in the repository, on the main branch:

```
git lfs install
# remove the leading "# " from the rule lines in .gitattributes, then:
git add --renormalize .
git commit -m "Switch on Git LFS for model files"
git push
```

`git add --renormalize .` moves the existing model files into LFS without rewriting history. Agents still cannot push model files until the host is allowed (option 1).

## On a new machine

Install Git LFS once (macOS: `brew install git-lfs`; Windows: included with Git for Windows; Linux: your package manager), then:

```
git lfs install
git clone https://github.com/matthew-whitfield-uk/future-jewellery
```

If you cloned before installing it, run `git lfs pull` in the repository.

## Storage

GitHub LFS has a free storage and bandwidth allowance per account; beyond it GitHub charges. Current limits: https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-storage-and-bandwidth-usage. At about 150 KB per piece per round this project will stay far inside any free allowance (estimate).
