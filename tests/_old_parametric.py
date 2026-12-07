"""Original code of find_rate_rotation, find_rate_shift, find_rate_shift_average, copied verbatim from
notebooks/parametric_study.ipynb at commit c6d29c9 (cells 16 and 26), before they were moved to blxline/parametric.py.
Only used by the tests, to check that the new functions give the same results. The imports of the notebook
(numpy, matplotlib.pyplot) are added at the top, because cell 16 used them from earlier cells."""
import numpy as np
import matplotlib.pyplot as plt

from scipy.ndimage import gaussian_filter
from scipy.stats import linregress

def find_rate_rotation(clas, ys, zs, **kwargs):
    fig, ax = plt.subplots(ncols=2, figsize=(13,7))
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
        y,z = y[r<kwargs.get('rmax',15)],z[r<kwargs.get('rmax',15)]
        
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
    rate = (alphas[1:]-alphas[0])/(180-clas[1:])
    rate[abs(rate)>30]=np.nan
    return linregress(180-clas,alphas).slope, linregress(180-clas,alphas).stderr

from scipy.ndimage import gaussian_filter
from scipy.stats import linregress
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def find_rate_shift(tilts, ys, zs, y0=0, **kwargs):
    fig, ax = plt.subplots(figsize=(5,3))
    shifts = []
    for i,tilt in enumerate(tilts):
        y,z=ys[i], zs[i]
        z = z[abs(y-y0)<0.5]
        shifts += [np.nanmedian(z)]
    # Slope 
    ax.errorbar(tilts, shifts)
    ax.set_aspect('equal')
    return linregress(tilts, np.array(shifts)).slope, linregress(tilts, np.array(shifts)).stderr

def find_rate_shift_average(tilts, ys, zs, ymin=-10, ymax=10, **kwargs):
    rates = []
    for y0 in np.linspace(ymin, ymax, 10):
        shifts = []
        for i,tilt in enumerate(tilts):
            y,z=ys[i], zs[i]
            z = z[abs(y-y0)<0.5]
            shifts += [np.nanmedian(z)]
        # Slope 
        rates += [linregress(tilts, np.array(shifts)).slope]
    rates = np.array(rates)
    return np.nanmean(rates), np.nanstd(rates)
