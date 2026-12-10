"""Widgets of notebooks/interactive_xlines.ipynb (section 2: interactive X-lines).

build_xline_ui(calc) builds the controls (conditions, parameters of the computation, display options) and the
buttons; the callbacks, the state (current and kept lines) and the calculator are nested in it. The functions that
only read the widgets take them as argument. Needs ipywidgets, and plotly for the 3D view.
"""
import ipywidgets as w
import matplotlib.pyplot as plt

from blxline.xlines import plot_xline, plot_xlines_3d, describe


def slider(cls, value, mn, mx, step, desc, style, layout):
    """Slider widget of class `cls` (e.g. ipywidgets.FloatSlider) with the given value, range, step and label."""
    return cls(value=value, min=mn, max=mx, step=step, description=desc, style=style, layout=layout)


def conditions_from_widgets(W):
    """Conditions [(column, centre, width), ...] chosen in the widgets W (CLA and tilt in deg; extra condition in the
    unit of its column, degrees for angles). The tilt and the extra condition are only added if selected."""
    conds = [('omni_CLA', W['cla'].value, W['cla_width'].value)]
    if W['use_tilt'].value:
        conds.append(('tilt', W['tilt'].value, W['tilt_width'].value))
    if W['extra_col'].value.strip():
        conds.append((W['extra_col'].value.strip(), W['extra_centre'].value, W['extra_width'].value))
    return conds


def parameters_from_widgets(W):
    """Parameters of the computation chosen in the widgets W (keyword arguments of XlineCalculator.get;
    distances in Re, sigma_map in grid cells, sigma_line in points)."""
    return dict(k_neighbors=W['k'].value, max_distance_barycenter=W['max_bary'].value, median_distance=W['median'].value,
                sigma_map=W['sigma_map'].value, sigma_line=W['sigma_line'].value)


def build_xline_ui(calc):
    """Builds the widgets to compute (or load from the caches) and plot X-lines with the XlineCalculator `calc`.

    Returns (W, state, ui):
      W: dict of the widgets (conditions, parameters of the computation, display options);
      state: {'current': result shown, 'kept': list of kept results} (results as returned by calc.get);
      ui: tuple of widgets to show with IPython.display.display(*ui).
    """
    style = {'description_width': '160px'}; lay = w.Layout(width='400px')

    W = dict(
        cla=slider(w.FloatSlider, 150, -180, 180, 5, 'CLA (deg)', style, lay),
        cla_width=slider(w.FloatSlider, 30, 5, 90, 5, 'CLA width (deg)', style, lay),
        use_tilt=w.Checkbox(value=True, description='select on tilt'),
        tilt=slider(w.FloatSlider, 0, -35, 35, 5, 'tilt (deg)', style, lay),
        tilt_width=slider(w.FloatSlider, 10, 1, 30, 1, 'tilt width (deg)', style, lay),
        extra_col=w.Text(value='', description='extra condition: column', style=style, layout=lay),
        extra_centre=w.FloatText(value=0, description='centre', style=style, layout=lay),
        extra_width=w.FloatText(value=1, description='width', style=style, layout=lay),
        k=slider(w.IntSlider, 1000, 100, 5000, 100, 'K neighbours', style, lay),
        max_bary=slider(w.FloatSlider, 1.5, 0.5, 5, 0.1, 'max dist. barycenter (Re)', style, lay),
        median=slider(w.FloatSlider, 3, 0.5, 6, 0.1, 'median dist. (Re)', style, lay),
        sigma_map=slider(w.IntSlider, 7, 0, 15, 1, 'sigma map', style, lay),
        sigma_line=slider(w.IntSlider, 1, 0, 5, 1, 'sigma line', style, lay),
        main_part=w.Checkbox(value=True, description='only the main part of the line'),
        max_gap=slider(w.FloatSlider, 2, 0.5, 6, 0.5, 'max gap (Re)', style, lay),
        show_map=w.Checkbox(value=False, description='show the Delta Vz map'),
        view3d=w.Checkbox(value=False, description='3D view'),
    )
    compute_button = w.Button(description='Compute / load', button_style='primary', icon='play')
    keep_button = w.Button(description='Keep this line', icon='thumb-tack')
    clear_button = w.Button(description='Clear kept lines', icon='trash')
    status = w.HTML()
    out = w.Output()

    state = {'current': None, 'kept': []}  # results shown: the current one and the kept ones
    COLORS = plt.cm.tab10.colors

    def draw():
        current, kept = state['current'], state['kept']
        # the current line first (purple), then the kept lines
        shown, colors, labels = [], [], []
        if current is not None and all(current['key'] != k['key'] for k in kept):
            shown, colors, labels = [current], ['purple'], [f'current: {describe(current)}']
        for i, r in enumerate(kept):
            shown.append(r); colors.append(COLORS[i % len(COLORS)]); labels.append(f'kept {i + 1}: {describe(r)}')
        main_part, max_gap = W['main_part'].value, W['max_gap'].value
        with out:
            out.clear_output(wait=True)
            if not shown:
                return
            if W['view3d'].value:
                hex_colors = ['#%02x%02x%02x' % tuple(int(255 * v) for v in c[:3]) if not isinstance(c, str) else c for c in colors]
                map_of = current if (W['show_map'].value and current is not None) else None
                plot_xlines_3d(shown, colors=hex_colors, labels=labels, main_part_only=main_part, max_gap=max_gap,
                               map_of=map_of).show()
            else:
                fig, ax = plt.subplots(figsize=(9, 5.5))
                for i, (r, c, l) in enumerate(zip(shown, colors, labels)):
                    if i == 0 and not W['show_map'].value:
                        r = {k: v for k, v in r.items() if k != 'DeltaVz'}  # background (circle, axes) without the map
                    plot_xline(r, ax=ax, main_part_only=main_part, max_gap=max_gap, line_color=c, label=l,
                               show_map=(i == 0), lw=3 if c == 'purple' else 2)
                ax.legend(fontsize=7, loc='upper left', bbox_to_anchor=(1.25 if W['show_map'].value else 1.02, 1))
                plt.show()

    def on_compute(_=None):
        conds = conditions_from_widgets(W)
        with_map = W['show_map'].value
        status.value = '<b>Working...</b> (about 15 s if this has never been computed, more the first time the dataset is read)'
        try:
            res = calc.get(conds, with_map=with_map, **parameters_from_widgets(W))
        except Exception as e:
            status.value = f'<b style="color:red">Error:</b> {type(e).__name__}: {e}'
            return
        state['current'] = res
        where = (f"loaded from the {res['saved_in']} cache" if res['from_cache']
                 else f"computed in {res['computing_time_s']} s and saved in your personal cache")
        status.value = f"{where} &mdash; {res['n_points']} points (after symmetries) &mdash; {describe(res)}"
        draw()

    def on_keep(_):
        if state['current'] is not None and all(state['current']['key'] != k['key'] for k in state['kept']):
            state['kept'].append(state['current'])
        draw()

    def on_clear(_):
        state['kept'] = []
        draw()

    compute_button.on_click(on_compute)
    keep_button.on_click(on_keep)
    clear_button.on_click(on_clear)
    for name in ['main_part', 'max_gap', 'view3d']:
        W[name].observe(lambda change: draw(), names='value')
    W['show_map'].observe(lambda change: on_compute() if change['new'] and state['current'] is not None else draw(),
                          names='value')

    box = lambda title, names: w.VBox([w.HTML(f'<b>{title}</b>')] + [W[n] for n in names])
    ui = (w.HBox([box('Conditions', ['cla', 'cla_width', 'use_tilt', 'tilt', 'tilt_width', 'extra_col', 'extra_centre', 'extra_width']),
                  box('Computation', ['k', 'max_bary', 'median', 'sigma_map', 'sigma_line']),
                  box('Display', ['main_part', 'max_gap', 'show_map', 'view3d'])]),
          w.HBox([compute_button, keep_button, clear_button]), status, out)
    return W, state, ui
