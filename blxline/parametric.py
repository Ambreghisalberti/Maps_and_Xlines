"""Rotation rate of the X-line with the IMF clock angle and shift rate with the dipole tilt.

Functions from Article3.ipynb (cell 16: find_rate_rotation; cell 26: find_rate_shift,
find_rate_shift_average), used by notebooks/parametric_study.ipynb. Docstrings added; unused code and arguments
removed (same results); corner cases fixed (NaN in Y, integer Z, tilts without points near y0).
The readers of the X-line files and the loops over the (clock angle, tilt) grid (Article3 cells 17-29) were moved
here from the notebook cells, with the same operations in the same order.
Positions are the Y, Z coordinates of the X-line points (Earth radii), angles in degrees.
"""
from scipy.ndimage import gaussian_filter
from scipy.stats import linregress
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from blxline.xlines import keep_main_part


# ----------------------------------------------------------------------------------------------------------------
# Reading the X-lines (BL: output of maps_and_xline.ipynb; models: frozen files of MODEL_LINES)
# ----------------------------------------------------------------------------------------------------------------
def bl_xline_path(xline_dir, cla, tilt=None):
    """File of the BL X-line saved by maps_and_xline.ipynb for this clock angle and tilt (degrees, integers of the
    paper grid, written as in the file names). tilt=None: slice on the clock angle only (all tilts)."""
    if tilt is None:
        return f'{xline_dir}/DeltaVz_cla{cla}.pkl'
    return f'{xline_dir}/DeltaVz_cla{cla}_tilt{tilt}.pkl'


def model_xline_path(model_dir, model, cla, tilt, coa=None):
    """File of a model X-line (frozen files, computed outside this repo) for this clock angle and tilt (degrees).
    model: 'DXL' (dominant X-line) or 'MSL' (maximum shear line), which also depend on the IMF cone angle `coa`
    (degrees: 75 in parametric_study, 90 in the comparison figure of maps_and_xline), or 'MRL' (maximum reconnection
    rate line, no cone angle in its file name). The file names differ between models (with or without '_')."""
    if model == 'MRL':
        return f'{model_dir}/MRL_cla{cla}_tilt{tilt}.pkl'
    return f'{model_dir}/{model}_cla_{cla}_coa_{coa}_tilt_{tilt}.pkl'


def bl_xline_reader(xline_dir, max_gap):
    """Function read(cla, tilt) -> (y, z) giving the BL X-line of bl_xline_path(xline_dir, cla, tilt) (Re), reduced
    to its main piece (keep_main_part with this max_gap, in Re).
    max_gap: 3 Re for the rates and most figures of Article3 (the X-lines of the CLA and tilt slices have holes of
    more than 2 Re that should not cut the line); 2 Re (default of keep_main_part) in the first figure (cell 5)."""
    def read(cla, tilt=None):
        res = pd.read_pickle(bl_xline_path(xline_dir, cla, tilt))
        return keep_main_part(res['Yxline'], res['Zxline'], max_gap=max_gap)
    return read


def model_xline_reader(model_dir, model):
    """Function read(cla, tilt) -> (y, z) giving the X-line of a model (Re) as saved (columns 'y', 'z', not
    converted). model: 'DXL' (cone angle 75 deg, the value used in Article3) or 'MRL'."""
    coa = 75 if model == 'DXL' else None

    def read(cla, tilt):
        res = pd.read_pickle(model_xline_path(model_dir, model, cla, tilt, coa=coa))
        return res['y'], res['z']
    return read


def read_xline_family(read_xline, clas, tilts):
    """X-lines of several slices, as two lists of numpy arrays ys, zs (Re), in the input format of the rate
    functions. clas, tilts: same length, the (clock angle, tilt) of each line (degrees; tilt None for the
    clock-angle-only BL X-lines). read_xline: function of bl_xline_reader or model_xline_reader."""
    ys, zs = [], []
    for cla, tilt in zip(clas, tilts):
        y, z = read_xline(cla, tilt)
        ys += [y]
        zs += [z]
    ys = [np.array(val) for val in ys]
    zs = [np.array(val) for val in zs]
    return ys, zs


# ----------------------------------------------------------------------------------------------------------------
# Rates on the (clock angle, tilt) grid of the paper
# ----------------------------------------------------------------------------------------------------------------
def rotation_rate_per_tilt(read_xline, clas, tilts, print_progress):
    """Rotation rate of the X-line with the clock angle (find_rate_rotation, over all clas) for each tilt
    (Article3 cells 17, 20, 22). clas: numpy array (deg). print_progress: print 'Done for tilt=...' after each tilt
    (as in cell 20, for the slow reading of the DXL files).
    Returns two lists (one value per tilt): rates and their stderr (deg of rotation per deg of clock angle)."""
    values, stds = [], []
    for tilt in tilts:
        ys, zs = read_xline_family(read_xline, clas, [tilt] * len(clas))
        val, std = find_rate_rotation(clas, ys, zs)
        values += [val]
        stds += [std]
        if print_progress:
            print(f'Done for tilt={tilt}°')
    return values, stds


def shift_rates_per_cla(read_xline, clas, tilts):
    """Shift rates of the X-line with the tilt (over all tilts) for each clock angle (Article3 cells 27, 28, 29):
    at Y = 0 Re, at Y = 4 Re (find_rate_shift) and averaged over -10 <= Y <= 10 Re (find_rate_shift_average).
    tilts: numpy array (deg).
    Returns six lists (one value per clock angle, Re per deg): values0, stds0, values4, stds4, values_avg,
    stds_avg (rate and stderr at Y = 0, at Y = 4; nanmean and nanstd of the rates over Y)."""
    values0, stds0 = [], []
    values4, stds4 = [], []
    values_avg, stds_avg = [], []
    for cla in clas:
        ys, zs = read_xline_family(read_xline, [cla] * len(tilts), tilts)
        val, std = find_rate_shift(tilts, ys, zs, y0=0)
        values0 += [val]
        stds0 += [std]
        val, std = find_rate_shift(tilts, ys, zs, y0=4)
        values4 += [val]
        stds4 += [std]
        val, std = find_rate_shift_average(tilts, ys, zs)
        values_avg += [val]
        stds_avg += [std]
    return values0, stds0, values4, stds4, values_avg, stds_avg


def plot_shift_rates(clas, rates):
    """Three panels (Article3 cell 30): shift rate vs clock angle at Y = 0 Re, at Y = 4 Re and averaged over Y, with
    error bars, one curve per X-line kind. rates: dict {label: output of shift_rates_per_cla}, in the order of the
    curves (BL, DXL, MRL). Returns fig, ax."""
    fig, ax = plt.subplots(ncols=3, figsize=(15, 5))
    for i in range(3):  # panel i shows the pair (values, stds) number i of shift_rates_per_cla
        for label, rates_of_line in rates.items():
            ax[i].errorbar(clas, rates_of_line[2 * i], yerr=rates_of_line[2 * i + 1], label=label)
        ax[i].legend()
    return fig, ax


def find_rate_rotation(clas, ys, zs, rmax=15):
    """Rotation rate of the X-line with the IMF clock angle.

    For each clock angle, Z is smoothed (gaussian, sigma 5 points), shifted so that Z = 0 at the point closest
    to Y = 0, the points beyond r = sqrt(Y^2 + Z^2) >= rmax are removed, and the angle of the line is the median of
    arctan(Z/Y) (deg) over its points with a positive angle. Plots the lines (left) and their angle vs 180 - CLA
    (right), with the bisector expectation (angle = (180 - CLA) / 2).
    clas : numpy array of IMF clock angles (deg); ys, zs : lists of arrays, Y and Z (Re) of the X-line for each
        clock angle. rmax : (Re) points farther from the origin are removed.
    Returns slope and stderr of the linear regression of the angle (deg) on 180 - CLA (deg), i.e. deg of
    rotation per deg of clock angle.
    """
    _, ax = plt.subplots(ncols=2, figsize=(13,7))
    alphas, errors = [], []
    for i,cla in enumerate(clas):
        y,z=ys[i], zs[i]
        # To remove false isolated points in the delta Vz = 0 maps
        # Should be useless but also have no negative impact for other curves
        
        #y,z = y[abs(z)<9], z[abs(z)<9]
        
        # To remove the artificial horizontal blocks 
        #(due to the fact that the points are grid points so there are discrete values of z that can be taken)
        z = gaussian_filter(np.asarray(z, dtype=float),5)  # float: gaussian_filter keeps the input dtype
        # Checking that the curve is increasing (ie central part of the curve, for eastward IMF only!!!)
        
        '''
        cond = (z[1:]-z[:-1])>-0.0001  
        y,z = y[:-1][cond],z[:-1][cond]
        '''
        # For possible residuals of COA or tilt that would shift the line, to remove the shift
        z = z-z[np.nanargmin(abs(y))]
        # To remove the non linear part of certain curves (such as current and rate at high latitudes)
        r = np.sqrt(y**2+z**2)
        y,z = y[r<rmax],z[r<rmax]
        
        ax[0].scatter(y,z,label=f'{round(cla,2)}', s=2)
        # Theoretical curve (compatible with bisector at the subsolar point)
        ax[0].plot(np.linspace(-15,15,50)*np.sin(cla*np.pi/180/2), np.linspace(-15,15,50)*np.cos(cla*np.pi/180/2))
        alpha = np.arctan(z/y)*180/np.pi
        # Remove the possible portions of the line that woule not fall on the upper right or lower left quadrants
        alpha = alpha[alpha>=0]
        alphas += [np.nanmedian(alpha)]
        errors += [np.nanstd(alpha)]
    ax[0].legend(loc='upper left', bbox_to_anchor=(0, 1, 0.5, 0.5))
    ax[0].set_aspect('equal')
    
    # Slope 
    ax[1].errorbar(180-clas, alphas, yerr=errors)
    # Theoretical curve (compatible with bisector at the subsolar point)
    ax[1].plot(np.linspace(0,180-np.min(clas),10),np.linspace(0,180-np.min(clas),10)/2,linestyle='--',color='grey')
    ax[1].set_aspect('equal')
    
    # Mean slope
    fit = linregress(180-clas,alphas)
    return fit.slope, fit.stderr


def _fit_without_nan(tilts, shifts):
    """Slope and stderr of the linear regression of shifts on tilts, without the tilts whose shift is NaN
    (no X-line point near y0). NaN if fewer than 2 tilts remain."""
    shifts = np.array(shifts)
    ok = ~np.isnan(shifts)
    if ok.all():
        fit = linregress(tilts, shifts)
    elif ok.sum() >= 2:
        fit = linregress(np.asarray(tilts)[ok], shifts[ok])
    else:
        return np.nan, np.nan
    return fit.slope, fit.stderr


def _shifts_at(ys, zs, y0, n_lines):
    """Z position (Re) of each of the first n_lines X-lines at Y = y0: median Z of its points with |Y - y0| < 0.5 Re
    (a band of 1 Re around y0, value of Article3 cell 26). NaN for a line without such points."""
    shifts = []
    for i in range(n_lines):
        y,z=ys[i], zs[i]
        z = z[abs(y-y0)<0.5]
        shifts += [np.nanmedian(z)]
    return shifts


def find_rate_shift(tilts, ys, zs, y0=0):
    """Shift rate of the X-line with the dipole tilt, at Y = y0.

    For each tilt, the shift is the median Z (Re) of the points with |Y - y0| < 0.5 Re; the tilts without such
    points are left out of the fit. Plots the shift vs tilt.
    tilts : numpy array of dipole tilts (deg); ys, zs : lists of arrays, Y and Z (Re) of the X-line for each tilt;
    y0 : Y (Re) where the shift is measured.
    Returns slope and stderr of the linear regression of the shift (Re) on the tilt (deg), in Re per deg.
    """
    _, ax = plt.subplots(figsize=(5,3))
    shifts = _shifts_at(ys, zs, y0, len(tilts))
    # Slope 
    ax.errorbar(tilts, shifts)
    ax.set_aspect('equal')
    return _fit_without_nan(tilts, shifts)

def find_rate_shift_average(tilts, ys, zs, ymin=-10, ymax=10):
    """Shift rate of the X-line with the dipole tilt, averaged over Y.

    Same as find_rate_shift (without the plot) for 10 values of y0 evenly spaced from ymin to ymax (Re).
    tilts : numpy array of dipole tilts (deg); ys, zs : lists of arrays, Y and Z (Re) of the X-line for each tilt.
    Returns the nanmean and nanstd of the 10 slopes (Re per deg).
    """
    rates = []
    for y0 in np.linspace(ymin, ymax, 10):
        shifts = _shifts_at(ys, zs, y0, len(tilts))
        # Slope 
        rates += [_fit_without_nan(tilts, shifts)[0]]
    rates = np.array(rates)
    return np.nanmean(rates), np.nanstd(rates)
