#!/bin/bash
# The "space" env lives in the JupyterHub container; reach it through one of my running kernels.
SPACE_PYTHON=/opt/conda/envs/space/bin/python
export MPLCONFIGDIR="$(cd "$(dirname "$0")" && pwd)/.mplconfig"
# The kernel command line may have options between python and -m (e.g. -Xfrozen_modules=off, since December 2026).
for pid in $(pgrep -u "$USER" -f "envs/space/bin/python.* -m ipykernel_launcher"); do
  P=/proc/$pid/root$SPACE_PYTHON
  if [ -x "$P" ]; then exec nice -n 19 "$P" "$@"; fi
done
# Since December 2026 the hub runs in a rootless podman container whose /proc/<pid>/root cannot be read: run the
# command inside that container instead (it mounts the home folder and /DATA at the same paths). The variables of
# this repo (BLXLINE_*, FIGDIR), PLOTLY_RENDERER and MPLCONFIGDIR are passed on.
C=$(podman ps -q --filter "name=jupyter-$USER" 2>/dev/null | head -1)
if [ -n "$C" ] && podman exec "$C" test -x "$SPACE_PYTHON"; then
  ENV_ARGS=(-e MPLCONFIGDIR)
  for v in $(compgen -e | grep -E '^(BLXLINE_|FIGDIR$|PLOTLY_RENDERER$)'); do ENV_ARGS+=(-e "$v"); done
  exec podman exec -i -w "$PWD" "${ENV_ARGS[@]}" "$C" nice -n 19 "$SPACE_PYTHON" "$@"
fi
echo "No running space kernel found: open a notebook with the space kernel in JupyterHub." >&2; exit 1
