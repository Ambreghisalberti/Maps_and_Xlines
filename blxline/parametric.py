"""Rotation rate of the X-line with the IMF clock angle and shift rate with the dipole tilt.

Functions from Article3.ipynb (cell 16: find_rate_rotation; cell 26: find_rate_shift,
find_rate_shift_average), used by notebooks/parametric_study.ipynb. Docstrings added; unused code and arguments
removed (same results).
Positions are the Y, Z coordinates of the X-line points (Earth radii), angles in degrees.
"""
from scipy.ndimage import gaussian_filter
from scipy.stats import linregress
import matplotlib.pyplot as plt
import numpy as np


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
        z = gaussian_filter(z,5)  
        # Checking that the curve is increasing (ie central part of the curve, for eastward IMF only!!!)
        
        '''
        cond = (z[1:]-z[:-1])>-0.0001  
        y,z = y[:-1][cond],z[:-1][cond]
        '''
        # For possible residuals of COA or tilt that would shift the line, to remove the shift
        z = z-z[np.argmin(abs(y))]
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


def find_rate_shift(tilts, ys, zs, y0=0):
    """Shift rate of the X-line with the dipole tilt, at Y = y0.

    For each tilt, the shift is the median Z (Re) of the points with |Y - y0| < 0.5 Re. Plots the shift vs tilt.
    tilts : numpy array of dipole tilts (deg); ys, zs : lists of arrays, Y and Z (Re) of the X-line for each tilt;
    y0 : Y (Re) where the shift is measured.
    Returns slope and stderr of the linear regression of the shift (Re) on the tilt (deg), in Re per deg.
    """
    _, ax = plt.subplots(figsize=(5,3))
    shifts = []
    for i in range(len(tilts)):
        y,z=ys[i], zs[i]
        z = z[abs(y-y0)<0.5]
        shifts += [np.nanmedian(z)]
    # Slope 
    ax.errorbar(tilts, shifts)
    ax.set_aspect('equal')
    fit = linregress(tilts, np.array(shifts))
    return fit.slope, fit.stderr

def find_rate_shift_average(tilts, ys, zs, ymin=-10, ymax=10):
    """Shift rate of the X-line with the dipole tilt, averaged over Y.

    Same as find_rate_shift (without the plot) for 10 values of y0 evenly spaced from ymin to ymax (Re).
    tilts : numpy array of dipole tilts (deg); ys, zs : lists of arrays, Y and Z (Re) of the X-line for each tilt.
    Returns the nanmean and nanstd of the 10 slopes (Re per deg).
    """
    rates = []
    for y0 in np.linspace(ymin, ymax, 10):
        shifts = []
        for i in range(len(tilts)):
            y,z=ys[i], zs[i]
            z = z[abs(y-y0)<0.5]
            shifts += [np.nanmedian(z)]
        # Slope 
        rates += [linregress(tilts, np.array(shifts)).slope]
    rates = np.array(rates)
    return np.nanmean(rates), np.nanstd(rates)
