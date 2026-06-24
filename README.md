
Some code examples to analyze the spectra from the radiacode 102 device.

The 2d_kcl.xml file is the result of about 2 days of acquiring a spectrum from a Potassium Chloride "salt shaker"

There is one analysis using "pure" python, and one using root.

Run

  python3 radiacode.py 2d_kcl.xml

  python3 -i  radiacode_root.py 2d_kcl.xml

  (you need the -i to stay in python; this emulates the behavior of a standard root session.)
  