# -*- coding: utf-8 -*-
"""
Custom boiler for steam gasification of corn stover
Modified from the original BioSTEAM boiler source code
"""

import biosteam as bst
import thermosteam as tmo

cost = bst.decorators.cost

@cost(
      'Dry biomass flow rate',
      'Gasifier',
      units='kg/hr',
      cost=14_000_000,      
      S=3600,
      n=0.53,
      CE=1000,
      BM=1.0
)
    
class MyBoiler(bst.Unit):
    """
    Steam gasification of corn stover to produce syngas.

    Inputs
    ------
    [0] Dried corn stover
    [1] Steam

    Outputs
    -------
    [0] Syngas
    [1] Solid residue (ash and unreacted biomass)
    """

    _N_ins = 2
    _N_outs = 2

    _units = {
        'Biomass flow rate': 'kg/hr',
        'Steam flow rate': 'kg/hr',
        'Dry biomass flow rate': 'kg/hr',
        'Gasification temperature': 'K',
        'Gasification pressure': 'Pa'
    }

    def __init__(self, ID='', ins=None,
                 outs=('syngas', 'solid_residue'),
                 thermo=None):

        super().__init__(ID, ins, outs, thermo)
        
        self.T_gasification = 700 + 273.15
        self.P_gasification = 101325
        
        self.glucan_conversion = 0.80
        self.shift_conversion = 0.20
        self.actual_shift_conversion = 0.20
        
    @property
    def syngas(self):
        return self.outs[0]

    @property
    def solid_residue(self):
        return self.outs[1]
        

    def _run(self):

        # Step 1: Identify the inlet streams
        corn_stover, steam = self.ins

        # Step 2: Identify the outlet streams
        syngas, solid_residue = self.outs

        # Step 3: Combine corn stover and steam
        syngas.mix_from([corn_stover, steam])

        # Step 4: Define an initial gasification reaction
        #The 80% conversions are illustrative placeholders, not literature-derived values.
        # Glucan (C6H10O5)
        gasification_rxns = tmo.ParallelReaction([

        # Glucan, Galactan, Mannan: C6H10O5
        tmo.Reaction(
            'Glucan + H2O -> 6 CO + 6 H2',
            reactant='Glucan', X=self.glucan_conversion, chemicals=syngas.chemicals
        ),
        
        # Xylan, Arabinan: C5H8O4
        tmo.Reaction(
            'Xylan + H2O -> 5 CO + 5 H2',
            reactant='Xylan', X=0.80, chemicals=syngas.chemicals
        ),
        
        tmo.Reaction(
            'Galactan + H2O -> 6 CO + 6 H2',
            reactant='Galactan', X=0.80, chemicals=syngas.chemicals
        ),

        tmo.Reaction(
            'Mannan + H2O -> 6 CO + 6 H2',
            reactant='Mannan', X=0.80, chemicals=syngas.chemicals
        ),

        tmo.Reaction(
            'Arabinan + H2O -> 5 CO + 5 H2',
            reactant='Arabinan', X=0.80, chemicals=syngas.chemicals
        ),

        # Sucrose: C12H22O11
        tmo.Reaction(
            'Sucrose + H2O -> 12 CO + 12 H2',
            reactant='Sucrose', X=0.80, chemicals=syngas.chemicals
        ),

        # Extract: C6H12O6
        tmo.Reaction(
            'Extract -> 6 CO + 6 H2',
            reactant='Extract', X=0.80, chemicals=syngas.chemicals
        ),

        # Acetate: C2H4O2
        tmo.Reaction(
            'Acetate -> 2 CO + 2 H2',
            reactant='Acetate', X=0.80, chemicals=syngas.chemicals
        ),
        
        tmo.Reaction(
            'Lignin + 5 H2O -> 8 CO + 9 H2',
            reactant='Lignin',
            X=0.80, chemicals=syngas.chemicals
        )

    ])

        self.gasification_reactions = gasification_rxns

        # Step 5: Apply gasification reactions
        gasification_rxns(syngas)
        
        # Step 5B: Water-gas shift reaction

        # Amount of water remaining after biomass gasification
        available_water = syngas.imol['Water']

        # Amount of CO available for the shift reaction
        available_CO = syngas.imol['CO']

        # Requested conversion from uncertainty.py
        requested_shift_conversion = self.shift_conversion

        # Calculate maximum conversion allowed by available water
        if available_CO > 0:
            max_shift_conversion = available_water / available_CO
        else:
            max_shift_conversion = 0.0

        # Prevent conversion from exceeding available water or CO
        actual_shift_conversion = min(
            requested_shift_conversion,
            max_shift_conversion,
            1.0
        )

        actual_shift_conversion = max(0.0, actual_shift_conversion)

        # Store effective conversion for analysis
        self.actual_shift_conversion = actual_shift_conversion

        # Apply feasible water-gas shift reaction
        water_gas_shift = tmo.Reaction(
            'CO + H2O -> CO2 + H2',
            reactant='CO',
            X=actual_shift_conversion, chemicals=syngas.chemicals
        )

        water_gas_shift(syngas)
        
        
        # Step 5C: Calculate syngas component ratios

        H2 = syngas.imol['H2']
        CO = syngas.imol['CO']
        CO2 = syngas.imol['CO2']

        # H2/CO ratio
        if CO > 0:
            H2_CO_ratio = H2 / CO
        else:
            H2_CO_ratio = None

        # Methanol stoichiometric number
        if (CO + CO2) > 0:
            SN = (H2 - CO2) / (CO + CO2)
        else:
            SN = None
            
        print("H2/CO ratio:", H2_CO_ratio)
        print("Methanol stoichiometric number:", SN)

        # Step 6: Placeholder for solid separation
        solid_residue.empty()
        
        solid_components = [
        'Glucan',
        'Xylan',
        'Galactan',
        'Arabinan',
        'Mannan',
        'Lignin',
        'Ash',
        'Protein',
        'Sucrose',
        'Extract',
        'Acetate'
        ]
        
        for chemical in solid_components:
            solid_residue.imol[chemical] = syngas.imol[chemical]
            syngas.imol[chemical] = 0

        # Set outlet phases
        syngas.phase = 'g'
        solid_residue.phase = 's'
        
        syngas.T = self.T_gasification
        syngas.P = self.P_gasification

        solid_residue.T = self.T_gasification
        solid_residue.P = self.P_gasification
        

        
    def _design(self):

        # Step 1: Identify the input streams
        corn_stover, steam = self.ins

        # Step 2: Set gasification operating conditions
        T_gasification = self.T_gasification
        P_gasification = self.P_gasification

        # Step 3: Calculate biomass feed rate
        biomass_flow = corn_stover.F_mass

        # Step 4: Calculate steam feed rate
        steam_flow = steam.F_mass
        
        dry_biomass_flow = corn_stover.F_mass - corn_stover.imass['Water']


        # Step 5: Store design results
        self.design_results['Biomass flow rate'] = biomass_flow
        self.design_results['Dry biomass flow rate'] = dry_biomass_flow
        self.design_results['Steam flow rate'] = steam_flow
        self.design_results['Gasification temperature'] = T_gasification
        self.design_results['Gasification pressure'] = P_gasification
        
        
  
       