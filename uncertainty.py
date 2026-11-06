# -*- coding: utf-8 -*-
"""
Created on Tue Nov  3 19:09:54 2026

@author: sccie
"""

# uncertainty.py

import biosteam as bst
import numpy as np
import thermosteam as tmo
import matplotlib.pyplot as plt

from systems import corn_stover_sys, BT, water_feed

# Creates a BioSTEAM model
model = bst.Model(corn_stover_sys)

# Indicator 1: Hydrogen production
#Measures H₂ output in kg/hr
@model.indicator(
    name='Hydrogen production',
    units='kg/hr'
)
def hydrogen_production():
    return BT.outs[0].imass['H2']

# Indicator 2: Carbon monoxide production
#Measures CO output in kg/hr
@model.indicator(
    name='CO production',
    units='kg/hr'
)
def CO_production():
    return BT.outs[0].imass['CO']

# Indicator 3: H2/CO molar ratio
#Evaluates syngas composition
@model.indicator(
    name='H2/CO ratio',
    units='mol/mol'
)
def H2_CO_ratio():
    syngas = BT.outs[0]

    H2 = syngas.imol['H2']
    CO = syngas.imol['CO']

    return H2 / CO if CO > 0 else np.nan

# Indicator 4: Gasifier purchase cost
#Evaluates equipment purchase cost
@model.indicator(
    name='Gasifier purchase cost',
    units='USD'
)
def gasifier_cost():
    return sum(BT.purchase_costs.values())

# Indicator 5: Actual water-gas shift conversion
#Tracks the feasible water-gas shift conversion
@model.indicator(
    name='Actual shift conversion',
    units='%'
)
def actual_shift_conversion():
    return BT.actual_shift_conversion * 100

#Parameter 1: Glucan conversion
@model.parameter(
    name='Glucan conversion',
    element=BT,
    units='%',
    bounds=(70, 90),
    baseline=80,
    distribution='uniform',
    coupled=True
)
def set_glucan_conversion(X):
    BT.glucan_conversion = X / 100
    
#Parameter 2: Water-gas shift conversion
@model.parameter(
    name='Water gas shift conversion',
    element=BT,
    units='%',
    bounds=(10, 30),
    baseline=20,
    distribution='uniform',
    coupled=True
)
def set_shift_conversion(X):
    BT.shift_conversion = X / 100
    
#Parameter 3: Steam feed rate
@model.parameter(
    name='Steam feed rate',
    element=BT,
    units='kg/hr',
    bounds=(15000, 25000),
    baseline=20000,
    distribution='uniform',
    coupled=True
)
def set_steam_feed_rate(flow):
    water_feed.imass['Water'] = flow
    
print(model)

print("\nPARAMETER DISTRIBUTIONS")
print(model.get_distribution_summary())

print("\nBASELINE PARAMETERS")
print(model.get_baseline_scenario())

#tutorial also evaluates the baseline scenario through the Model itself
baseline_scenario = model.get_baseline_scenario()

print("\nBASELINE INDICATOR RESULTS")
print(model(baseline_scenario))


#19.2.4 Monte Carlo uncertainty analysis
N_samples = 200

# Make samples reproducible
np.random.seed(1234) # For consistent results
# Generate Latin Hypercube samples
samples = model.sample(N_samples, rule='L') # For Latin-Hypercube sampling

# Load samples into the model
model.load_samples(samples, sort=True)
model.exception_hook = 'raise'
model.evaluate(notify=50)
results = model.table

print(results)

results.to_csv('uncertainty_results.csv')


full_problem_space = model.table.copy()
print(full_problem_space)

format_units = tmo.units_of_measure.format_units

ylabel = f"Hydrogen production [{format_units('kg/hr')}]"
xlabel = f"CO production [{format_units('kg/hr')}]"


def plot_uncertainty(table):  # This function will be useful later
    fig, ax, axes = bst.plots.plot_kde(
        y=table[hydrogen_production.index],
        x=table[CO_production.index],
        ylabel=ylabel,
        xlabel=xlabel,
        aspect_ratio=1.1,
    )


plot_uncertainty(full_problem_space)
plt.show()
