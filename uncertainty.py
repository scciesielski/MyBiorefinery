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

#19.3 Sensitivity with Spearman’s rank order correlation
#p ranges -1 to 1. +1 positive relationship, -1 negative

df_rho, df_p = model.spearman_r()

# Print correlations with hydrogen production
print("\nSPEARMAN CORRELATION - HYDROGEN PRODUCTION")
print(df_rho[hydrogen_production.index])

# Create a tornado plot
bst.plots.plot_spearman_1d(
    df_rho[hydrogen_production.index],
    index=[i.describe() for i in model.parameters],
    name='Hydrogen production [kg/hr]'
)

plt.show()


# Spearman correlation - CO production
print("\nSPEARMAN CORRELATION - CO PRODUCTION")
print(df_rho[CO_production.index])

bst.plots.plot_spearman_1d(
    df_rho[CO_production.index],
    index=[i.describe() for i in model.parameters],
    name='CO production [kg/hr]'
)

plt.show()


# Spearman correlation - H2/CO ratio
print("\nSPEARMAN CORRELATION - H2/CO RATIO")
print(df_rho[H2_CO_ratio.index])

bst.plots.plot_spearman_1d(
    df_rho[H2_CO_ratio.index],
    index=[i.describe() for i in model.parameters],
    name='H2/CO ratio [mol/mol]'
)

plt.show()

#Section 19.4 - evalutes on uncertain parameter at a time
#holds other params at baseline values

baseline, lower, upper = model.single_point_sensitivity()

print('BASELINE')
print('--------')
print(baseline)
print()

print('LOWER')
print('-----')
print(lower)
print()

print('UPPER')
print('-----')
print(upper)


# Create a tornado plot for hydrogen production

#parameter description
index = [
    i.describe(distribution=False)
    for i in model.parameters
]

#hydrogen production
metric_index = hydrogen_production.index

lb = lower[metric_index].to_numpy(copy=True)
ub = upper[metric_index].to_numpy(copy=True)

bst.plots.plot_single_point_sensitivity(
    baseline[metric_index],
    lb,
    ub,
    name='Hydrogen production [kg/hr]',
    index=index
)

plt.show()

# Plot 2: CO production
metric_index = CO_production.index

lb = lower[metric_index].to_numpy(copy=True)
ub = upper[metric_index].to_numpy(copy=True)

bst.plots.plot_single_point_sensitivity(
    baseline[metric_index],
    lb,
    ub,
    name='CO production [kg/hr]',
    index=index
)

plt.show()


# Plot 3: H2/CO molar ratio
metric_index = H2_CO_ratio.index

lb = lower[metric_index].to_numpy(copy=True)
ub = upper[metric_index].to_numpy(copy=True)

bst.plots.plot_single_point_sensitivity(
    baseline[metric_index],
    lb,
    ub,
    name='H2/CO ratio [mol/mol]',
    index=index
)

plt.show()




#19.5 Scenario analysis

# Disable sampling of the two reaction conversions
set_glucan_conversion.active = False
set_shift_conversion.active = False

# Conservative scenario
set_glucan_conversion(70)
set_shift_conversion(10)

model.evaluate()  # Reevaluate at the conservative scenario sub-space
conservative_scenario_subspace = model.table.copy()

# Prospective (improved) scenario
set_glucan_conversion(90)
set_shift_conversion(30)

model.evaluate()  # Reevaluate at the prospective scenario sub-space
prospective_scenario_subspace = model.table.copy()


# Compare three scenarios using Monte Carlo results

scenarios = [
    'full problem space',
    'conservative scenario sub-space',
    'prospective scenario sub-space',
]

data = [
    full_problem_space,
    conservative_scenario_subspace,
    prospective_scenario_subspace,
]


# Plot 1: Hydrogen production
dct = bst.plots.plot_montecarlo(
    data=np.array([i[hydrogen_production.index] for i in data]),
    xmarks=[i.replace(' ', '\n') for i in scenarios]
)

plt.ylabel('Hydrogen production [kg/hr]')
plt.show()


# Plot 2: CO production
dct = bst.plots.plot_montecarlo(
    data=np.array([i[CO_production.index] for i in data]),
    xmarks=[i.replace(' ', '\n') for i in scenarios]
)

plt.ylabel('CO production [kg/hr]')
plt.show()


# Plot 3: H2/CO ratio
dct = bst.plots.plot_montecarlo(
    data=np.array([i[H2_CO_ratio.index] for i in data]),
    xmarks=[i.replace(' ', '\n') for i in scenarios]
)

plt.ylabel('H2/CO ratio [mol/mol]')
plt.show()


# Compare prospective and conservative scenarios

improvement = (
    prospective_scenario_subspace
    - conservative_scenario_subspace
)

fig, ax, axes = bst.plots.plot_kde(
    y=improvement[hydrogen_production.index],
    x=improvement[CO_production.index],
    ylabel=r'$\Delta$ Hydrogen production [kg/hr]',
    xlabel=r'$\Delta$ CO production [kg/hr]',
    aspect_ratio=1.1,
)

plt.show()

