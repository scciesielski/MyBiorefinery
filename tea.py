# -*- coding: utf-8 -*-
"""
Created on Thu Nov  5 20:26:02 2026

@author: sccie
"""

import biosteam as bst

#11.1

class GasificationTEA(bst.TEA):
    """
    Techno-economic analysis for corn stover
    steam gasification to produce syngas.
    """

    def __init__(
        self, system, IRR, duration, depreciation,
        income_tax, operating_days, lang_factor,
        construction_schedule, WC_over_FCI,
        labor_cost, fringe_benefits, property_tax,
        property_insurance, supplies, maintenance,
        administration
    ):

        # Initialize parent TEA class
        super().__init__(
            system, IRR, duration, depreciation,
            income_tax, operating_days, lang_factor,
            construction_schedule,
            startup_months=0,
            startup_FOCfrac=0,
            startup_VOCfrac=0,
            startup_salesfrac=0,
            finance_interest=0,
            finance_years=0,
            finance_fraction=0,
            WC_over_FCI=WC_over_FCI
        )

        # Store operating cost parameters
        self.labor_cost = labor_cost
        self.fringe_benefits = fringe_benefits
        self.property_tax = property_tax
        self.property_insurance = property_insurance
        self.supplies = supplies
        self.maintenance = maintenance
        self.administration = administration

    # Direct Permanent Investment
    def _DPI(self, installed_equipment_cost):
        return installed_equipment_cost

    # Total Depreciable Capital
    def _TDC(self, DPI):
        return DPI

    # Fixed Capital Investment
    def _FCI(self, TDC):
        return TDC

    # Fixed Operating Cost
    def _FOC(self, FCI):
        return (
            FCI * (
                self.property_tax
                + self.property_insurance
                + self.maintenance
                + self.administration
            )
            + self.labor_cost * (
                1
                + self.fringe_benefits
                + self.supplies
            )
        )
    
#11.2 Cash Flow Analysis and Results
from systems import corn_stover_sys, BT

# Check the gasifier's chemical registry
print("\nCHECK GASIFIER CHEMICALS")

print("Chemical IDs:")
print(BT.thermo.chemicals.IDs)

print("\nCheck reaction chemical names:")

for ID in ['Glucan', 'H2O', 'H2', 'CO', 'CO2']:
    try:
        print(ID, "=", BT.thermo.chemicals[ID])
    except KeyError:
        print(ID, "= NOT FOUND")
        
# Simulate the gasification system
corn_stover_sys.simulate()

print("\nCHEMICALS USED BY GASIFIER")
print(BT.thermo.chemicals.IDs)

print("\nCHECK HYDROGEN")
print(BT.thermo.chemicals['H2'])

# Create TEA object
tea = GasificationTEA(
    system=corn_stover_sys,
    IRR=0.15,
    duration=(2027, 2047),
    depreciation='MACRS7',
    income_tax=0.21,
    operating_days=200,
    lang_factor=3,
    construction_schedule=(0.4, 0.6),
    WC_over_FCI=0.05,
    labor_cost=2.5e6,
    fringe_benefits=0.4,
    property_tax=0.001,
    property_insurance=0.005,
    supplies=0.20,
    maintenance=0.01,
    administration=0.005
)

# Print TEA summary
tea.show()

cashflow_table = tea.get_cashflow_table()

print("\nCASH FLOW ANALYSIS")
print(cashflow_table)

# Calculate minimum syngas selling price FIRST

syngas = BT.outs[0]

MSP = tea.solve_price(syngas)  # USD/kg

print("\nMINIMUM SYNGAS SELLING PRICE")
print("MSP:", MSP, "USD/kg")

# Assign the calculated selling price
syngas.price = MSP


# Calculate annual syngas production cost

products = [syngas]

costs = tea.production_costs(products)  # USD/yr

print("\nANNUAL SYNGAS PRODUCTION COST")
print(costs / 1e6)  # Million USD/yr


# Confirm TEA results at the calculated price
tea.show()


# Calculate internal rate of return
calculated_IRR = tea.solve_IRR()

print("\nINTERNAL RATE OF RETURN")
print("Calculated IRR:", calculated_IRR)


# Save TEA report without flowsheet diagram
tea.save_report(
    'gasification_TEA_report.xlsx',
    sheets=[
        'Itemized costs',
        'Stream table',
        'Utilities',
        'Design requirements',
        'CAPEX',
        'OPEX'
    ]
)

#cashflow_table.to_excel('gasification_cashflow.xlsx')

print("TEA report saved successfully!")


#11.3 
#first downloaded blocs in terminal
import blocs as blc
from systems import corn_stover_sys, BT
from streams import corn_stover

corn_stover.ID = 'cornstover'
incentive_tea = blc.create_incentivized_tea(
    system=corn_stover_sys,
    incentive_numbers=[13, 14],
    state='Louisiana',
    isconventional=True,
    cogeneration_unit=None,
    feedstock=corn_stover,
    ethanol_product=syngas,
    IRR=0.15,
    duration=(2027, 2047),
    depreciation='MACRS7',
    federal_income_tax=0.21,
    operating_days=200,
    lang_factor=3,
    construction_schedule=(0.4, 0.6),
    WC_over_FCI=0.05,
    labor_cost=2.5e6,
    fringe_benefits=0.4,
    property_tax=0.001,
    property_insurance=0.005,
    supplies=0.20,
    maintenance=0.01,
    administration=0.005,
)

incentive_tea.IRR = incentive_tea.solve_IRR()
incentive_tea.show()

df = incentive_tea.get_cashflow_table()
print(df['Incentives [MM$]'])
print(blc.create_incentivized_tea.__doc__)

