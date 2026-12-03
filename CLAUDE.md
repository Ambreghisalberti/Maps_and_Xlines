# Maps_and_Xlines

Part of the BL / X-line pipeline (steps 5–7: Delta Vz maps, X-line, parametric study, interactive X-lines + web app). Companion repo: BoundaryLayerDetection, in the same PycharmProjects folder. Both were split from ~/BL_Xline_minimal (GitHub: Xlines_BL_maps), which must not be modified.

## Rules
- Notebook cells are verbatim copies of the original notebooks on kaa (see PROVENANCE.md). Do not change results; any cleaning must reproduce the same outputs (check with tools/run_nb.py and tools/compare.py).
- Work step by step and only do what is asked. Ask when several similar versions of code exist.
- Never overwrite or delete data files. Outputs go under OUT (blxline/paths.py, default /DATA/ghisalberti/BL_Xline_minimal_outputs), shared by both repos.
- The notebooks need the "space" Jupyter kernel (python 3.10) from the JupyterHub container on kaa; tools/space_python.sh reaches it from a shell while a space kernel is running.
- Commit or push only when asked.
