# -*- coding: utf-8 -*-
"""
Created on Thu Oct 15 17:26:29 2026

@author: sccie
"""

import biosteam as bst
from streams import corn_stover
from boiler import MyBoiler

# Create the hammer mill and connect the corn stover feed
mill = bst.HammerMill(
    'mill',
    ins=corn_stover,
    outs='milled_corn_stover'
)

# 2. Drying (Target: <= 5 wt% moisture)
dryer = bst.DrumDryer(
    'dryer',
    ins=(mill.outs[0], 'dryer_air', 'natural_gas'),
    outs=('dried_corn_stover', 'hot_air', 'emissions'),
    moisture_content=0.05,
    split =dict(Water=1.0)
    #what fraction of each chemical goes into the hot-gas outlet
)

# Step 1: Create liquid water feed
water_feed = bst.Stream(
    'water_feed',
    Water=20000,
    units='kg/hr',
    T=298.15,      # 25°C
    P=1e5,         # 1 bar
    phase='l'
)

# Step 2: Heat water to produce steam
steam_heater = bst.HXutility(
    'steam_heater',
    ins=water_feed,
    outs='steam',
    T=973.15,      # 700°C
    rigorous=True
)

        
BT = MyBoiler(
    'BT',
    ins=(dryer.outs[0], steam_heater.outs[0]),
    outs=('syngas', 'solid_residue')
)

# Create a system containing the hammer mill
corn_stover_sys = bst.System(
    'corn_stover_sys',
    path=(mill, dryer, steam_heater, BT),
)

# Simulate the system
corn_stover_sys.simulate()


# # 1. Initial feed
# print("\n1. INLET: CORN STOVER")
# corn_stover.show()

# # 2. After milling
# print("\n2. OUTLET: MILLED CORN STOVER")
# mill.outs[0].show()

# # 3. After drying
# print("\n3. OUTLET: DRIED CORN STOVER")
# dryer.outs[0].show()

# # 7. Unit design information
# print("\nHAMMER MILL DESIGN RESULTS")
# print(mill.design_results)

# print("\nDRYER DESIGN RESULTS")
# print(dryer.design_results)

# print("\nBT DESIGN RESULTS")
# print(BT.design_results)

# # 8. Unit diagrams
# mill.show()
# dryer.show()
# BT.show()


# # Display the hammer mill
# mill.show()
# dryer.show()

print("\nRAW SYNGAS")
BT.outs[0].show()

print("\nSOLID RESIDUE")
BT.outs[1].show()

print("\nGASIFIER DESIGN RESULTS")
print(BT.design_results)

print("\nGASIFIER PURCHASE COST")
print(BT.purchase_costs)

print("\nGASIFIER INSTALLED COST")
print(BT.installed_cost)