import signal
import sys
import os
import numpy as np
import xml.etree.ElementTree as XML

import ROOT

# energy calibration
def EC(ch, a0,a1,a2):
    return a0 + a1 * ch + a2 * ch * ch


def signal_handler(sig, frame):
    print("\nExiting...")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)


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
    root = tree.getroot()

    # Go down to the first ResultData block
    result = root.find(".//ResultData")

    name = result.findtext(".//SampleInfo/Name")
    start_time = result.findtext(".//StartTime")
    end_time = result.findtext(".//EndTime")
    serial = result.findtext(".//SerialNumber")
    
    energy = result.find(".//EnergySpectrum")
    a0, a1, a2 = [
        float(c.text)
        for c in energy.findall(".//EnergyCalibration/Coefficients/Coefficient")
    ]
    


    nchan = int(energy.findtext("NumberOfChannels"))
    meas_time = float(energy.findtext("MeasurementTime"))
    live_time = float(energy.findtext("LiveTime"))

    # Read all DataPoint values
    counts = np.array([int(x.text) for x in energy.findall(".//Spectrum/DataPoint")], dtype=np.float64)
    counts = counts[:-1] # eliminate the last data point

    ch = np.arange(len(counts),dtype=np.float64)
    E = a0 + a1*ch + a2*ch**2


    
    print("Name:", name)
    print("Serial:", serial)
    print("Start:", start_time)
    print("End:", end_time)
    print("Channels:", nchan)
    print("Measurement time:", meas_time)
    print("Live time:", live_time)
    print("First 10 bins:", counts[:10])
    print("Total counts:", sum(counts))

    T = ROOT.TCanvas("c","Spectrum")
    T.SetLogy()
    
    g = ROOT.TGraph(len(E),E,counts)
    g.SetTitle("Spectrum;Energy (keV);Counts")

    
    g.Draw()
    g.Fit("gaus", "","", Emin,Emax)
