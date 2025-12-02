import numpy as np 
import math

gas_const_air = 287.050
mol_wt_water = 18.0150
mol_wt_air = 28.9640
epsilon = mol_wt_water/mol_wt_air
MAGNUS_A = 17.67
MAGNUS_B = 243.5  # °C


def dewpoint_from_specific_humidity(p,q):
    """
    p: pressure array (hectopascal)
    q: specific humidity (kg/kg)
    """

    assert p.shape == q.shape, "Pressure and humidity arrays must have same shape."

    # Step 1: Mixing ratio (kg/kg)
    w = q / (1 - q)
    
    # Step 2: Vapor pressure (hPa)
    e = (w * p) / (epsilon + w)
    
    # Step 3: Dewpoint using Magnus formula
    Td = (MAGNUS_B * np.log(e / 6.112)) / (MAGNUS_A - np.log(e / 6.112))
    return Td

