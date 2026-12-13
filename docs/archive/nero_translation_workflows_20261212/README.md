# Preserved workflows from the NERO translation research branch

The five files here are exact, unmodified copies of GitHub Actions workflows from commit `8e4f8676a5d5b48412ad6a84b4e47b5f0f952c1d` of branch `research/nero-translation-expansion-20261212`. They are deliberately outside `.github/workflows` because these experiments are complete, the original YAML files refer to the former `tex/NERO_NMI_R2` layout, and activating them on the main branch could launch large translation jobs. Research source scripts and results have later versions on main. The merge commit contains both branch heads as parents, preserving the complete historical research versions without overwriting newer work.

To inspect any historical file, run `git show 8e4f8676a5d5b48412ad6a84b4e47b5f0f952c1d:path/to/file`. The active manuscript is `tex/main2.tex` following the repository layout refactor.
