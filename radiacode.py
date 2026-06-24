import signal
import sys
import os

import xml.etree.ElementTree as XML
import numpy as np
import matplotlib.pyplot as plt

from scipy.optimize import curve_fit


def signal_handler(sig, frame):
    print("\nExiting...")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)


def gaus(x, A, mu, sigma, B):
    return A*np.exp(-(x-mu)**2/(2*sigma**2)) + B

def fit_func(x, A, mu, sigma, B):
    return A * np.exp(-(x - mu)**2 / (2 * sigma**2)) + B



if len(sys.argv) == 1:
    print ("Usage: ", sys.argv[0], " <filename>")
    sys.exit(1)

if not os.path.exists(sys.argv[1]):
    print ("File", sys.argv[1], " not found")
    sys.exit(1)

#--------------------

Emin=1350
Emax=1550



with open(sys.argv[1],"r") as f:


    tree = XML.parse(f)
    energy = tree.find(".//EnergySpectrum")

    a0, a1, a2 = [
        float(c.text)
        for c in energy.findall(".//EnergyCalibration/Coefficients/Coefficient")
    ]
    
    counts = np.array([int(dp.text) for dp in energy.findall(".//Spectrum/DataPoint")])
    counts = counts[:-1] # eliminate the last data point
    ch = np.arange(len(counts))

    E = a0 + a1*ch + a2*ch**2
    
    
    mask = (E >= Emin) & (E <= Emax)
    
    p0 = [10000, 1461, 30, 10]  # initial guesses
    
    
    popt, pcov = curve_fit(
        gaus,
        E[mask],
        counts[mask],
        p0=p0
    )
    
    
    A, mu, sigma, B = popt
    print("A = ", A)
    print("mu= ", mu)
    print("Sigma = ", sigma)
    print("B = ", B)
    
    xfit = np.linspace(Emin, Emax, 2500)

    #print (E)
    
    plt.step(E, counts, where="mid", label="Spectrum")
    plt.plot(xfit, gaus(xfit, *popt), "r-", label="Fit")
    plt.yscale("log")
    plt.xlabel("Energy (keV)")
    plt.ylabel("Counts")
    plt.legend()
    plt.tight_layout()
    plt.show()
    f.close()
    sys.exit(0)

    
