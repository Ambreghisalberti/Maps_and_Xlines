# Maps_and_Xlines

Part of the BL / X-line pipeline (steps 5–7: Delta Vz maps, X-line, parametric study, interactive X-lines + web app). Companion repo: BoundaryLayerDetection, in the same PycharmProjects folder.
Both were split from ~/BL_Xline_minimal (GitHub: Ambreghisalberti/Xlines_BL_maps), which must not be modified.

## General rules
- Notebook cells are verbatim copies of the original notebooks on kaa (see PROVENANCE.md). Any change must give the same results.
- Work step by step and only do what is asked. Ask when several similar versions of code exist.
- Never overwrite or delete data files. Never write into the reference folder `/DATA/ghisalberti/BL_Xline_minimal_outputs`.

## Machines
- The code is edited on the local computer (PyCharm). The data (`/DATA/ghisalberti/...`) and the "space" Python environment exist only on kaa (`ssh ghisalberti@kaa`, login shell zsh; outside the lab network the short name does not resolve: use `ssh ghisalberti@kaa.lpp.polytechnique.fr`).
- The two machines do NOT share their home folder: local code must be copied to kaa to be tested. Use rsync, not GitHub.

## Workflow for every code change (follow these steps in order)
1. **Edit locally**, in this folder. Do not commit. Tell the user which files changed so they can review the diff in PyCharm (Git → Show Diff / Commit window).
2. **Ask for permission to test on kaa.** Do nothing on kaa before the user says yes.
3. **Copy the working files to kaa** (uncommitted changes included):
   `rsync -a --delete --exclude .git --exclude .idea --exclude data/ --exclude main.py ./ ghisalberti@kaa:~/test_code/Maps_and_Xlines/`
   (Dec 2026: rsync is not installed on kaa. Copy with tar into a new, empty folder instead:
   `tar -cz --exclude=.git --exclude=.idea --exclude=./data --exclude=./main.py --exclude=.venv --exclude=__pycache__ . | ssh ghisalberti@kaa 'tar -xz -C <new folder>'`.
   Another session may be testing in `~/test_code/Maps_and_Xlines` at the same time: use a separate folder.)
4. **Run on kaa into a separate test folder**, never into the reference folder:
   - `REF=/DATA/ghisalberti/BL_Xline_minimal_outputs` (results before the change, read only)
   - `TEST=/DATA/ghisalberti/test_outputs/Maps_and_Xlines` (results after the change)
   - `cd ~/test_code/Maps_and_Xlines && BLXLINE_OUT=$TEST tools/space_python.sh tools/run_nb.py notebooks/<nb>.ipynb > $TEST/run_<nb>.log 2>&1`
   - `tools/space_python.sh` needs a running "space" kernel in JupyterHub on kaa: if none is found, ask the user to open a notebook with that kernel.
   - Long runs: start them with nohup in the background and check the log.
   - Only run the notebooks affected by the change.
5. **Compare** `$TEST` with `$REF` (`tools/compare.py NEW REF`, `tools/compare_tracked.py`). The test passes only if everything is IDENTICAL.
6. **If the test passes**: report the comparison to the user, then `git commit` and `git push` (from the local folder). Then ask whether to delete `$TEST` (some files are ~10 GB).
   **If anything differs or crashes**: do not commit or push. Report the differences (which file and column, how many values, max difference) and wait for the user.

## Local workflow (while kaa is not reachable, from December 2026 for a few weeks)
Same steps 1 and 6 as above. Steps 2 to 5 are replaced by a local test (no permission needed: nothing leaves this
computer). It checks that the results are the same before and after the change, in the same environment, on the
same dataset: it does not compare with `$REF` (made on kaa with other library versions).
- Environment: `.venv/bin/python` (python 3.10, numpy 2.2, pandas 2.3; kaa has numpy 2.5, pandas 3.1).
- Everything is written under `data/test_outputs/` (ignored by git). Never write into `data/reference/`,
  `data/model_xlines/` or `data/sample/`.
- **Before**: the code of the last commit, in a separate worktree:
  `git worktree add ~/tmp/Maps_and_Xlines_before HEAD` (a folder outside the repo; remove it after with
  `git worktree remove ~/tmp/Maps_and_Xlines_before`). **After**: the working folder.
- Dataset (`BLXLINE_OUT` must contain it under the name
  `BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl`, a symlink is fine):
  - quick test, every change: the 2 % sample `data/sample/` (a few minutes);
  - changes of the computation (maps, selection, KNN, X-line): also a larger part (e.g. 20 %:
    `df.sample(frac=0.2, random_state=0).sort_index()`) or the whole Zenodo file
    `BL_dataset_multisat_limited.pkl` (`blxline.data.download`, 1.1 GB, about 1 h for the 182 maps; 30 GB of RAM
    here, about 5 GB needed). Ask the user before a run of more than ~15 min.
- Run, for each affected notebook, once with the before code and once with the after code:
  `BLXLINE_OUT=<before|after output folder> BLXLINE_MODEL_LINES=$PWD/data/model_xlines .venv/bin/python tools/run_nb.py notebooks/<nb>.ipynb > <folder>/run_<nb>.log 2>&1`
  (`parametric_study.ipynb`: add `--track <variables of data/reference/run_final_chain.sh> --dump <folder>/tracked.pkl`).
- Compare: `.venv/bin/python tools/compare.py AFTER BEFORE` for each of the 182 `xlines/*.pkl`,
  `tools/compare_tracked.py` for the tracked variables, and the figures byte for byte (`cmp`). Pass only if
  everything is IDENTICAL; then report, commit and push (step 6) and ask whether to delete `data/test_outputs/`.
- Unit tests: `BLXLINE_REF_XLINES=data/reference/xlines BLXLINE_MODEL_LINES=data/model_xlines .venv/bin/python -m unittest discover -s tests`.
- Keep a list of what was only tested locally (in PROVENANCE.md or a memory note): when kaa is back, one run of all
  the notebooks there against `$REF` checks these changes together. A change of `blxline/maps.py` can only be checked
  in BoundaryLayerDetection on kaa.

## Agents (defined in ~/.claude/agents/)
- `reformer`: cleaning (names, comments, functions out of notebooks, duplicates). Does step 1 only.
- `tester`: steps 3–5 (same results on kaa data, corner-case tests in `tests/`, repetitions inside and between the two projects).
  Call it only after the user allowed testing on kaa. Commit/push (step 6) stays in the main session.

## Testing this repo
- Input: symlink the reference map dataset into the test folder: `ln -s "$REF/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl" $TEST/`.
- Compare: the 182 files of `xlines/` (`DeltaVz_cla*_tilt*.pkl`, `DeltaVz_cla*.pkl`) with `tools/compare.py`, and `parametric_study.ipynb` with `run_nb.py --track ... --dump` + `tools/compare_tracked.py` against `$REF/final_article3.pkl` (the tracked variables are listed in `$REF/run_final_chain.sh`).
- `interactive_xlines.ipynb` / `blxline/xlines.py`: the X-lines computed with the paper parameters must equal those of `xline_cache/` (checked in the notebook). Increase `XLINE_CODE_VERSION` if the computation changes on purpose.
- A change in `blxline/maps.py` must also be checked in BoundaryLayerDetection (the file exists in both repos).
