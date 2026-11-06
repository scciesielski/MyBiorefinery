# # -*- coding: utf-8 -*-
# """
# Created on Tue Oct 13 19:53:58 2026

# @author: sccie
# """

# # #define chemicals

# #existing corn stover biorefiners in bioindustrial park
# #https://biosteam.readthedocs.io/en/latest/API/biorefineries/cellulosic/index.html

# # from biorefineries import cellulosic
# # cs = cellulosic.Biorefinery('corn stover ethanol')
# # print(cs.chemicals.IDs)

# # chemicals needed to represent corn stover:
# #     Bioindustrail-park,cellulosic, corn:https://biosteam.readthedocs.io/en/latest/API/biorefineries/cellulosic/index.html
# #     github chemicals py: https://github.com/BioSTEAMDevelopmentGroup/Bioindustrial-Park/blob/master/biorefineries/cellulosic/chemicals.py
    

# # chemicals.py

import thermosteam as tmo

# 1. Define standard chemicals
Water = tmo.Chemical('Water')
Methanol = tmo.Chemical('Methanol')
Glucose = tmo.Chemical('Glucose')
Xylose = tmo.Chemical('Xylose')
Sucrose = tmo.Chemical('Sucrose')


CO2 = tmo.Chemical('CarbonDioxide')
H2 = tmo.Chemical('Hydrogen')
CO = tmo.Chemical('CarbonMonoxide')
N2 = tmo.Chemical('Nitrogen')
O2 = tmo.Chemical('Oxygen')
CH4 = tmo.Chemical('Methane')

#for bt
SO2 = tmo.Chemical('SulfurDioxide').copy('SO2')
CaO = tmo.Chemical('CaO')
CaOH2 = tmo.Chemical('CalciumHydroxide').copy('Ca(OH)2')
CaSO4 = tmo.Chemical('CalciumSulfate').copy('CaSO4')

Cp_cellulosic = 1.364
cal2joule = 4.184
rho = 1540 

# 2. Define biomass components
# These are pseudo-components, not ordinary database chemicals.
Glucan = tmo.Chemical(
    'Glucan',
    search_db=False,
    default=True,
    formula='C6H10O5',
    Cp=Cp_cellulosic,
    Hf=-233200 * cal2joule,
    rho=rho,
    phase='s'
)

Xylan = tmo.Chemical(
    'Xylan',
    search_db=False,
    formula='C5H8O4',
    Cp=Cp_cellulosic,
    Hf=-182100*cal2joule,
    rho = rho,
    phase='s'
)

Galactan = Glucan.copy('Galactan')
Mannan = Glucan.copy('Mannan')
Arabinan = Xylan.copy('Arabinan')

Lignin = tmo.Chemical(
    'Lignin', search_db=False,
    formula='C8H8O3', phase='s', 
    Hf=-108248*cal2joule,
    rho = rho,
    default=True
)

Acetate = tmo.Chemical('AceticAcid').copy('Acetate')

Protein = tmo.Chemical(
    'Protein', search_db=False,
    formula='CH1.57O0.31N0.29S0.007',
    Hf=-17618*cal2joule, phase='s',
    default=True
)

Extract = Glucose.copy('Extract')

#Silica (SiO2) is a stand-in for the ash fraction
Ash = tmo.Chemical(
    'Ash', search_db=False,
    formula='SiO2', phase='s', default=True
)


# 4. Assemble the chemicals into one collection
chemicals = tmo.Chemicals([
    Water, Methanol, Glucose, Xylose, Sucrose,
    CO2, H2, CO, N2, O2, CH4, SO2, CaO, CaOH2, CaSO4,
    Glucan, Xylan, Galactan, Arabinan, Mannan,
    Lignin, Acetate, Protein, Extract, Ash
])

# 5. Compile the collection
chemicals.compile()


# Define chemical aliases for gasification reactions TEA

chemicals.set_alias('Hydrogen', 'H2')
chemicals.set_alias('CarbonMonoxide', 'CO')
chemicals.set_alias('CarbonDioxide', 'CO2')
chemicals.set_alias('Water', 'H2O')

#These lines do not create new chemicals. They simply make the existing chemicals accessible using the shorter names required by your reaction equations.