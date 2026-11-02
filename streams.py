# -*- coding: utf-8 -*-
"""
Created on Tue Oct 13 19:55:49 2026

@author: sccie
"""

# streams.py

import thermosteam as tmo
from my_chemicals import chemicals

# Set the thermodynamic chemicals for the streams
tmo.settings.set_thermo(chemicals)

# Create a corn stover feed stream
corn_stover = tmo.Stream(
    'corn stover',
    Glucan=0.28,
    Xylan=0.1562,
    Galactan=0.001144,
    Arabinan=0.01904,
    Mannan=0.0048,
    Lignin=0.12608,
    Acetate=0.01448,
    Protein=0.0248,
    Extract=0.1172,
    Ash=0.03944,
    Sucrose=0.00616,
    Water=0.2,
    total_flow=104229.16,
    units='kg/hr',
    price=0.05158816935126135,
)

# Display the stream
corn_stover.show()

