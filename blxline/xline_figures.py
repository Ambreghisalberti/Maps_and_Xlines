"""Plotting helpers of the figures of maps_and_xline.ipynb and parametric_study.ipynb (Delta Vz maps and X-lines in
the (Y, Z) plane).

The code was moved out of the notebook cells (FinalMapsPaper cells 303, 286, 292, 630; Article3 cells 5, 6, 7, 9,
32) with the same plotting calls, in the same order, so that the figures are unchanged.
Conventions: Y, Z in Earth radii (Y and Z of the magnetopause grid of make_mp_grid), Delta Vz in km/s,
angles in radians unless the name ends with _deg.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patheffects as PathEffects
from spok.models.planetary import Magnetosheath
from spok.plot import planet_env

from blxline.maps import gaussian_filter_nan_datas, gaussian_filter_nan_1d, plot_CLA_sector
from blxline.xlines import compute_xline, select_slice, keep_main_part
from blxline.parametric import model_xline_path

# Letters of the panels, in reading order
PANEL_LETTERS = ['a)', 'b)', 'c)', 'd)',
                 'e)', 'f)', 'g)', 'h)',
                 'i)', 'j)', 'k)', 'l)',
                 'm)', 'n)', 'o)', 'p)',
                 'q)', 'r)', 's)', 't)',
                 'u)', 'v)', 'w)', 'x)']

# Smoothing (in grid cells) of the Delta Vz maps for display only (the X-lines are found on maps smoothed with
# sigma_map=7, see compute_xline). Value of the paper figures.
MAP_DISPLAY_SIGMA = 3


# ----------------------------------------------------------------------------------------------------------------
# Axes and figure layout
# ----------------------------------------------------------------------------------------------------------------
def layout_yz_axes(fig, axes, earth_env_first=False):
    """Same frame for every (Y, Z) panel: limits +-17 Re, equal aspect, dashed Y = 0 and Z = 0 axes, and the Earth
    environment of spok seen from the Sun at X = 0 (Shue 1998 magnetopause, Jelinek 2012 bow shock).
    axes: iterable of the axes of fig.

    earth_env_first: order of the two steps, kept as in the original notebooks because it changes the figure:
    spok's layout_earth_env sets the limits to +-16 Re and calls plt.tight_layout().
      False (FinalMapsPaper figures, maps_and_xline.ipynb): limits and axes first, then layout_earth_env, so the
            panels end with limits +-16 Re;
      True (Article3 figures, parametric_study.ipynb): layout_earth_env first, then limits +-17 Re and the axes.
    """
    msh = Magnetosheath(magnetopause='mp_shue1998', bow_shock='bs_jelinek2012')
    for a in axes:
        if earth_env_first:
            _draw_earth_env(fig, a, msh)
        a.set_xlim(-17, 17)
        a.set_ylim(-17, 17)
        a.set_aspect('equal')
        a.axvline(0, linestyle='--', color='k')
        a.axhline(0, linestyle='--', color='k')
        if not earth_env_first:
            _draw_earth_env(fig, a, msh)


def _draw_earth_env(fig, a, msh):
    """Magnetopause and bow shock of `msh` in the plane X = 0 (spok), on the axes `a` of fig (limits set to +-16 Re,
    plt.tight_layout() called)."""
    _, _ = planet_env.layout_earth_env(msh, figure=fig, axes=np.array([a]), x_slice=0, x_lim=(-16, 16),
                                       y_lim=(-16, 16), z_lim=(-16, 16))


def hide_y_ticks(axes):
    """Remove the y ticks and label of these axes (panels that share the y axis of the first column)."""
    for a in axes:
        a.set_yticks([])
        a.set_ylabel('')


def hide_x_ticks(axes):
    """Remove the x ticks and label of these axes (panels that share the x axis of the last row)."""
    for a in axes:
        a.set_xticks([])
        a.set_xlabel('')


def add_column_colorbar(fig, ax_bottom, im, label):
    """Horizontal colorbar of the image `im`, under the axes `ax_bottom` (the bottom panel of a column whose maps all
    share the scale of `im`), below its tick labels and axis label."""
    cbar_ax = ax_bottom.inset_axes([0.1, -0.42, 0.8, 0.05])  # narrower than the panel: tick labels of neighbours apart
    cbar = fig.colorbar(im, cax=cbar_ax, orientation='horizontal')
    cbar.set_label(label)
    return cbar


def make_map_row_figure(n_maps, wspace):
    """Figure with one row of n_maps panels.
    No colorbar: each map is drawn with its own colour scale (max |Delta Vz| of the map, to see its structure), so a
    single colorbar would be wrong for all panels but one (before: the colorbar of the last panel).
    wspace: space between the panels (0.05 for the clock angle maps, 0.01 for the tilt maps, as in the paper).
    Returns fig and the array of the n_maps axes."""
    fig = plt.figure(figsize=((n_maps + 1) * 2.2, 2.5))  # width of the paper figure (with its colorbar): titles apart
    gs = fig.add_gridspec(1, n_maps, wspace=wspace)
    ax = np.array([fig.add_subplot(gs[0, i]) for i in range(n_maps)])
    return fig, ax


# ----------------------------------------------------------------------------------------------------------------
# Panels
# ----------------------------------------------------------------------------------------------------------------
def plot_delta_vz_map(ax, Ymp, Zmp, delta_vz, vmax=None):
    """Delta Vz map (km/s) on the (Y, Z) grid, with a colour scale symmetric around 0 (red: Vz > Vz_MSH, blue:
    Vz < Vz_MSH), so that the Delta Vz = 0 line is white. vmax: top of the scale; None: max |Delta Vz| of this map.
    Returns the QuadMesh (for the colorbar)."""
    if vmax is None:
        vmax = np.nanmax(abs(delta_vz))
    return ax.pcolormesh(Ymp, Zmp, delta_vz, cmap='seismic', vmin=-vmax, vmax=vmax)


def plot_slice_map(ax, df, conditions, grid, k_neighbors):
    """Compute (compute_xline) and plot the Delta Vz map of one slice, smoothed for display (MAP_DISPLAY_SIGMA).
    conditions: list of (column, centre, width), angles in RADIANS. grid: (Xmp, Ymp, Zmp).
    Returns the QuadMesh and the points of the slice (select_slice, used for the title)."""
    Xmp, Ymp, Zmp = grid
    temp = select_slice(df, conditions)
    mapped_feature = compute_xline(df, conditions, k_neighbors=k_neighbors, degrees=False, grid=grid)['DeltaVz']
    mapped_feature = gaussian_filter_nan_datas(mapped_feature, MAP_DISPLAY_SIGMA)
    im = plot_delta_vz_map(ax, Ymp, Zmp, mapped_feature)
    return im, temp


def slice_range_title(symbol, values):
    """Title '<symbol> in [min; max]' (degrees, rounded to 0.01) of the angles `values` (radians) of a slice: the
    real extent of the data used. symbol: LaTeX without $, e.g. r'\\theta_{cl}' or r'\\Psi'.
    For clock angles, give the values brought around the centre (wrap_cla_around), else min/max are wrong for a
    slice crossing 180 deg."""
    return '$' + symbol + r' \in$' + f' [{round(np.nanmin(values)*180/np.pi,2)}°;{round(np.nanmax(values)*180/np.pi,2)}°]'


def mark_panel(ax, letter, cla_min, cla_max):
    """Clock angle sector [cla_min, cla_max] (radians) drawn in the top right corner, and the panel letter in the
    top left corner."""
    plot_CLA_sector(13, 13, 2.5, cla_min, cla_max, ax)
    ax.text(-15, 12, letter, fontsize='xx-large')


def scatter_xlines(ax, ys, zs, labels):
    """Scatter plot of several X-lines (one colour per line), legend outside the axes on the right."""
    for y, z, label in zip(ys, zs, labels):
        ax.scatter(y, z, label=label, s=2)
    ax.legend(bbox_to_anchor=(1.3, 1))


def plot_xline_families(ys_cla, zs_cla, labels_cla, ys_tilt, zs_tilt, labels_tilt):
    """Two panels: X-lines for several clock angles (left) and for several tilts (right) (FinalMapsPaper cell 303).
    Returns fig, ax."""
    fig, ax = plt.subplots(ncols=2)
    scatter_xlines(ax[0], ys_cla, zs_cla, labels_cla)
    scatter_xlines(ax[1], ys_tilt, zs_tilt, labels_tilt)
    layout_yz_axes(fig, ax, earth_env_first=False)
    return fig, ax


def plot_xlines_figure(ys, zs, labels, max_abs_z=9):
    """One panel with several X-lines (maps_clas_zoom2.png, maps_tilts_zoom2.png): only the points with
    |Z| < max_abs_z (Re) are shown (9 Re in the paper figures). Returns fig, ax."""
    fig, ax = plt.subplots(figsize=(4, 4))
    for i in range(len(ys)):
        ax.scatter(ys[i][abs(zs[i]) < max_abs_z], zs[i][abs(zs[i]) < max_abs_z], label=labels[i], s=2)
    ax.legend(loc='center left', bbox_to_anchor=(1, 0, 0.05, 1), fontsize='x-small')
    ax.set_title(r'$\Delta V_z=0$' + f' lines')
    layout_yz_axes(fig, [ax], earth_env_first=False)
    return fig, ax


# ----------------------------------------------------------------------------------------------------------------
# Comparison with the models (comparison_models_jgr3.png, FinalMapsPaper cell 630)
# ----------------------------------------------------------------------------------------------------------------
def read_model_xlines(model_dir, cla, tilt):
    """X-lines of the models for this clock angle and tilt (degrees, integers), from the frozen files of model_dir:
    DXL (cone angle 90 deg), MRL, and MSL (cone angle 90 deg; not read for CLA = 180 deg, as in the paper figure).
    Returns a dict {'DXL': (y, z), 'MRL': (y, z), 'MSL': (y, z) or None}, Y and Z in Re."""
    coord = pd.read_pickle(model_xline_path(model_dir, 'DXL', cla, tilt, coa=90))
    lines = {'DXL': (coord['y'], coord['z'])}
    coord = pd.read_pickle(model_xline_path(model_dir, 'MRL', cla, tilt))
    lines['MRL'] = (coord['y'], coord['z'])
    lines['MSL'] = None
    if cla != 180:
        coord = pd.read_pickle(model_xline_path(model_dir, 'MSL', cla, tilt, coa=90))
        lines['MSL'] = (coord['y'], coord['z'])
    return lines


def plot_model_xlines(ax, lines):
    """DXL (white with a black border, so that it is seen on the red/blue map), MRL (orange) and MSL (grey) of
    read_model_xlines."""
    y, z = lines['DXL']
    line, = ax.plot(y, z, linewidth=3, color='w', label='DXL')
    line.set_path_effects([
        PathEffects.Stroke(linewidth=5, foreground='black'),  # The border
        PathEffects.Normal()])
    ax.plot(*lines['MRL'], linewidth=3, color='orange', label='MRL')
    if lines['MSL'] is not None:
        ax.plot(*lines['MSL'], linewidth=4, color='grey', label='MSL')


def n_first_points_hidden(cla, tilt):
    """Number of points removed at the start of the BL X-line in the comparison figure (chosen by hand for the paper
    figure, for a few (clock angle, tilt) in degrees; the reason is not recorded). 1 for the others."""
    if cla == 180 and tilt == -10:
        nb = 30
    elif cla == 155 and tilt == -10:
        nb = 30
    elif cla == 135 and tilt == -22:
        nb = 10
    elif cla == 120 and tilt == -30:
        nb = 10
    elif cla == 120 and tilt == -22:
        nb = 20
    else:
        nb = 1
    return nb


def bl_xline_to_plot(y, z, cla, tilt):
    """BL X-line as shown in the comparison figure: main piece only (keep_main_part, max_gap=2 Re), Z smoothed along
    the line (sigma = 1 point; the line was computed with sigma_line=0 so that the smoothing is done after removing
    the other pieces), and the first points removed (n_first_points_hidden)."""
    y_measure, z_measure = keep_main_part(y, z)
    z_measure = gaussian_filter_nan_1d(z_measure, 1)
    nb = n_first_points_hidden(cla, tilt)
    return y_measure[nb:], z_measure[nb:]


def common_vmax_per_column(maps):
    """Top of the colour scale of each clock angle column of the comparison figure: max |Delta Vz| over the maps of
    the column (maps[i_cla][j_tilt]), so that the maps of a column share the same scale and one colorbar.
    Computed on the maps as they are drawn, i.e. smoothed for display (MAP_DISPLAY_SIGMA): the raw maps have higher
    peaks, which would leave the top of the scale unused (before: computed on the raw maps)."""
    vmax = np.zeros(len(maps))
    for i, maps_of_column in enumerate(maps):
        vmax[i] = max(np.nanmax(abs(gaussian_filter_nan_datas(mappy, MAP_DISPLAY_SIGMA))) for mappy in maps_of_column)
    return vmax


def plot_comparison_with_models(ys, zs, maps, grid, model_dir, *, clas_deg, tilts_deg, std_cla_deg, std_tilt_deg,
                                vmax=None):
    """Figure comparing the BL X-lines with the model X-lines (DXL, MRL, MSL): one row per tilt, one column per clock
    angle, each panel on its Delta Vz map (smoothed for display).

    ys, zs, maps: output of blxline.xlines.xlines_on_cla_tilt_table, indexed [i_cla][j_tilt].
    clas_deg, tilts_deg: centres of the slices (degrees, integers: used in the model file names).
    std_cla_deg, std_tilt_deg: widths of the slices (degrees), for the sectors and the row/column titles.
    vmax: None: each map with its own colour scale (first pass of the original cell), and no colorbar, since no single
        scale applies to several panels. Else array of the top of the scale of each clock angle column
        (common_vmax_per_column, second pass), with one colorbar under each column. (Before: one colorbar per tilt
        row, with the scale of the last panel of the row, which was wrong for the other panels.)
    Returns fig.
    """
    Xmp, Ymp, Zmp = grid
    clas = clas_deg
    tilts = tilts_deg
    std_cla = std_cla_deg/180*np.pi
    std_tilt = std_tilt_deg*np.pi/180
    nb_sectors_cla = len(clas)
    nb_sectors_tilt = len(tilts)

    ncols = nb_sectors_cla
    nrows = nb_sectors_tilt
    fig = plt.figure(figsize=(ncols*3, nrows*3))
    gs = fig.add_gridspec(nrows, ncols, hspace=0.05, wspace=0.05)
    ax = []
    for j in range(nb_sectors_tilt):
        ax_row = []
        for i in range(nb_sectors_cla):
            a = fig.add_subplot(gs[j, i])
            ax_row.append(a)
        ax.append(ax_row)
    ax = np.array(ax)

    count = 0
    for j, tilt in enumerate(tilts):
        for i, cla in enumerate(clas):
            model_lines = read_model_xlines(model_dir, cla, tilt)
            mapped_feature_smoothed = gaussian_filter_nan_datas(maps[i][j], MAP_DISPLAY_SIGMA)
            panel_vmax = np.nanmax(abs(mapped_feature_smoothed)) if vmax is None else vmax[i]
            y_measure, z_measure = bl_xline_to_plot(ys[i][j], zs[i][j], cla, tilt)
            im = plot_delta_vz_map(ax[j, i], Ymp, Zmp, mapped_feature_smoothed, vmax=panel_vmax)
            mark_panel(ax[j, i], PANEL_LETTERS[count], cla*np.pi/180-std_cla, cla*np.pi/180+std_cla)
            plot_model_xlines(ax[j, i], model_lines)
            ax[j, i].plot(y_measure, z_measure, label=r'$\Delta V_z = 0$ BL', color='purple', linewidth=4)
            count += 1
            if vmax is not None and j == nb_sectors_tilt - 1:
                # common scale of the column: one colorbar under it
                add_column_colorbar(fig, ax[j, i], im, r'$\Delta V_z$ (km/s)')

    for i in range(nb_sectors_cla):
        ax[0, i].annotate(f'CLA '+r'$\in$'+f' [{round(clas[i] - std_cla*180/np.pi,2)}°;{round(clas[i]+std_cla*180/np.pi,2)}°]',
                          xy=(0.5, 1), xytext=(0, 20), xycoords='axes fraction', textcoords='offset points',
                          size='large', ha='center', va='baseline', weight='bold')
    for j in range(nb_sectors_tilt):
        ax[j, 0].annotate(f'Tilt '+r'$\in$'+f'[{round(tilts[j]-std_tilt*180/np.pi,2)}°;{round(tilts[j]+std_tilt*180/np.pi,2)}°]',
                          xy=(-0.1, 0.5), xytext=(-40, 0), xycoords='axes fraction', textcoords='offset points',
                          size='large', ha='right', va='center', weight='bold', rotation=90)

    layout_yz_axes(fig, ax.flatten(), earth_env_first=False)
    ax[-1, -1].legend(loc='lower right')
    hide_y_ticks(ax[:, 1:].flatten())
    hide_x_ticks(ax[:-1, :].flatten())
    return fig


# ----------------------------------------------------------------------------------------------------------------
# X-lines on the (clock angle, tilt) grid of the paper (parametric_study.ipynb, Article3 cells 5, 6, 7, 9, 32)
# ----------------------------------------------------------------------------------------------------------------
# Symbols of the legends and titles: IMF clock angle and dipole tilt
CLA_SYMBOL = r'$\theta_{cl}$'
TILT_SYMBOL = r'$\Psi$'


def panel_grid(n_panels, ncols, panel_size):
    """Figure with ncols columns and as many rows as needed for n_panels square panels of panel_size inches
    (plt.subplots: ax is a 2D array, the panels are filled row by row, the last ones may stay empty)."""
    nrows = int(np.ceil(n_panels/ncols))
    fig, ax = plt.subplots(ncols=ncols, nrows=nrows, figsize=(ncols*panel_size, nrows*panel_size))
    return fig, ax


def plot_xlines_grid(read_xline, clas, tilts, *, one_panel_per, scatter, ncols, panel_size):
    """One panel per clock angle (one curve per tilt), or one panel per tilt (one curve per clock angle).

    read_xline: function (cla, tilt) -> (y, z) in Re (blxline.parametric.bl_xline_reader or model_xline_reader).
    clas, tilts: degrees. one_panel_per: 'cla' (Article3 cells 5, 6, 7) or 'tilt' (cell 9).
    scatter: True: points (s=3; the BL X-lines are made of several contours put end to end, which plot would join by
        straight segments, see the markdown under cell 9); False: lines (plt.plot).
    The frame of each panel is set right after its curves (layout_yz_axes with earth_env_first=True, as in Article3)
    and before its title: this order is kept because spok calls plt.tight_layout() at each panel.
    Returns fig, ax.
    """
    if one_panel_per == 'cla':
        panels, curves, panel_symbol, curve_symbol = clas, tilts, CLA_SYMBOL, TILT_SYMBOL
    else:
        panels, curves, panel_symbol, curve_symbol = tilts, clas, TILT_SYMBOL, CLA_SYMBOL
    fig, ax = panel_grid(len(panels), ncols, panel_size)
    count = 0
    for panel_value in panels:
        a = ax[count//ncols, count % ncols]
        for curve_value in curves:
            cla, tilt = (panel_value, curve_value) if one_panel_per == 'cla' else (curve_value, panel_value)
            y, z = read_xline(cla, tilt)
            if scatter:
                a.scatter(y, z, label=curve_symbol + f'={curve_value}°', s=3)
            else:
                a.plot(y, z, label=curve_symbol + f'={curve_value}°')
        a.legend()
        layout_yz_axes(fig, [a], earth_env_first=True)
        a.set_title(panel_symbol + f'={panel_value}°')
        count += 1
    return fig, ax


def plot_bl_and_models_grid(read_bl, read_dxl, read_mrl, clas, tilts, *, ncols, panel_size):
    """One panel per (tilt, clock angle) (Article3 cell 32, rows of tilts): BL X-line (points, s=3, see
    plot_xlines_grid) and DXL, MRL model X-lines (lines). read_*: functions (cla, tilt) -> (y, z) in Re.
    Here the title is set before the frame (order of the original cell). Returns fig, ax."""
    fig, ax = panel_grid(len(tilts)*len(clas), ncols, panel_size)
    count = 0
    for tilt in tilts:
        for cla in clas:
            a = ax[count//ncols, count % ncols]
            a.scatter(*read_bl(cla, tilt), label='BL', s=3)
            a.plot(*read_dxl(cla, tilt), label='DXL')
            a.plot(*read_mrl(cla, tilt), label='MRL')
            a.set_title(CLA_SYMBOL + f'={cla}°, ' + r'$\Psi=$' + f'{tilt}°')
            a.legend()
            layout_yz_axes(fig, [a], earth_env_first=True)
            count += 1
    return fig, ax
