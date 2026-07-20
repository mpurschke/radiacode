
Some code examples to analyze the spectra from the radiacode 102 device.

The 2d_kcl.xml file is the result of about 2 days of acquiring a spectrum from a Potassium Chloride "salt shaker"

The 4d_background.xml file is the result of 4 days of acquiring a
background spectrum. (I moved the Radiacode about 3m away from the
salt shaker. I should have gone further.)

There is one analysis using "pure" python, and two versions using root.

Run

  python3 radiacode.py 2d_kcl.xml

  python3 -i  radiacode_root.py 2d_kcl.xml
  (you need the -i to stay in python; this emulates the behavior of a standard root session.)

Since I am a C++ guy, I made a pure-C++ version of the above. For me, this is easier to work with, but that's just me...
This is radiacode.C (from my experiemnt's convention to call compiled code .cc and root macros .C - no deeper meaning).
