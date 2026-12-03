# Maps_and_Xlines

Part of the BL / X-line pipeline (steps 5–7: Delta Vz maps, X-line, parametric study, interactive X-lines + web app). Companion repo: BoundaryLayerDetection, in the same PycharmProjects folder.
Both were split from ~/BL_Xline_minimal (GitHub: Ambreghisalberti/Xlines_BL_maps), which must not be modified.

## General rules
- Notebook cells are verbatim copies of the original notebooks on kaa (see PROVENANCE.md). Any change must give the same results.
- Work step by step and only do what is asked. Ask when several similar versions of code exist.
- Never overwrite or delete data files. Never write into the reference folder `/DATA/ghisalberti/BL_Xline_minimal_outputs`.

## Machines
- The code is edited on the local computer (PyCharm). The data (`/DATA/ghisalberti/...`) and the "space" Python environment exist only on kaa (`ssh ghisalberti@kaa`, login shell zsh).
- The two machines do NOT share their home folder: local code must be copied to kaa to be tested. Use rsync, not GitHub.

## Workflow for every code change (follow these steps in order)
1. **Edit locally**, in this folder. Do not commit. Tell the user which files changed so they can review the diff in PyCharm (Git → Show Diff / Commit window).
2. **Ask for permission to test on kaa.** Do nothing on kaa before the user says yes.
3. **Copy the working files to kaa** (uncommitted changes included):
   `rsync -a --delete --exclude .git --exclude .idea --exclude data/ --exclude main.py ./ ghisalberti@kaa:~/test_code/Maps_and_Xlines/`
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

## Agents (defined in ~/.claude/agents/)
- `reformer`: cleaning (names, comments, functions out of notebooks, duplicates). Does step 1 only.
- `tester`: steps 3–5 (same results on kaa data, corner-case tests in `tests/`, repetitions inside and between the two projects).
  Call it only after the user allowed testing on kaa. Commit/push (step 6) stays in the main session.

## Testing this repo
- Input: symlink the reference map dataset into the test folder: `ln -s "$REF/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl" $TEST/`.
- Compare: the 182 files of `xlines/` (`DeltaVz_cla*_tilt*.pkl`, `DeltaVz_cla*.pkl`) with `tools/compare.py`, and `parametric_study.ipynb` with `run_nb.py --track ... --dump` + `tools/compare_tracked.py` against `$REF/final_article3.pkl` (the tracked variables are listed in `$REF/run_final_chain.sh`).
- `interactive_xlines.ipynb` / `blxline/xlines.py`: the X-lines computed with the paper parameters must equal those of `xline_cache/` (checked in the notebook). Increase `XLINE_CODE_VERSION` if the computation changes on purpose.
- A change in `blxline/maps.py` must also be checked in BoundaryLayerDetection (the file exists in both repos).
