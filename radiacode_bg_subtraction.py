import argparse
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



if len(sys.argv) < 3:
    print ("Usage: ", sys.argv[0], " <filename>")
    sys.exit(1)

if not os.path.exists(sys.argv[1]):
    print ("File", sys.argv[1], " not found")
    sys.exit(1)

if not os.path.exists(sys.argv[2]):
    print ("File", sys.argv[2], " not found")
    sys.exit(1)

#--------------------

Emin=1350
Emax=1550


parser = argparse.ArgumentParser(description=" Arguments file file_background")
parser.add_argument('--log', action='store_true', help="set spectra to log")
parser.add_argument("spectrum")
parser.add_argument("spectrum_bg")

args = parser.parse_args()



with open(args.spectrum,"r") as f:

    tree = XML.parse(f)
    f.close()

with open(args.spectrum_bg,"r") as f:

    bg = XML.parse(f)
    f.close()
    


    
energy = tree.find(".//EnergySpectrum")
counts = np.array([int(dp.text) for dp in energy.findall(".//Spectrum/DataPoint")])
counts = counts[:-1] # eliminate the last data point
ch = np.arange(len(counts))

bg_energy = bg.find(".//EnergySpectrum")
bg_counts = np.array([int(dp.text) for dp in bg_energy.findall(".//Spectrum/DataPoint")])
bg_counts = bg_counts[:-1] # eliminate the last data point


a0, a1, a2 = [
    float(c.text)
    for c in energy.findall(".//EnergyCalibration/Coefficients/Coefficient")
]

livetime = float(energy.findall(".//LiveTime")[0].text)
livetime_bg = float(bg_energy.findall(".//LiveTime")[0].text)

print (f"livetime = {livetime}, livetime_bg = {livetime_bg}")

scale = livetime / livetime_bg

subtracted_counts  = counts - scale * bg_counts

#for i in ch:
#    print (f"{i}   {counts[i]}  {scale * bg_counts[i]}   {subtracted_counts[i]}")

E = a0 + a1*ch + a2*ch**2
    
    
    # mask = (E >= Emin) & (E <= Emax)
    
    # p0 = [10000, 1461, 30, 10]  # initial guesses
    
    
    # popt, pcov = curve_fit(
    #     gaus,
    #     E[mask],
    #     counts[mask],
    #     p0=p0
    # )
    
    
    # A, mu, sigma, B = popt
    # print("A = ", A)
    # print("mu= ", mu)
    # print("Sigma = ", sigma)
    # print("B = ", B)
    
    # xfit = np.linspace(Emin, Emax, 2500)

    # #print (E)
    
plt.step(E, subtracted_counts, where="mid", label="Spectrum")
#plt.plot(xfit, gaus(xfit, *popt), "r-", label="Fit")
if args.log:
    plt.yscale("log")
plt.xlabel("Energy (keV)")
plt.ylabel("Counts")
plt.legend()
plt.tight_layout()
plt.show()
sys.exit(0)

    
