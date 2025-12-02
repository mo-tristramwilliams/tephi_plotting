import iris 
import numpy as np
import matplotlib.pyplot as plt 
import metpy.calc as mpcalc 
from metpy.units import units 
import tephi 

def load_70_levels(cell):
    return cell > 0



fname = './data/20251030T1200Z/umqvaa_pc000.cutout'
lat_targ = 80
long_targ = 54
t = 0

cubes = iris.load(fname)
p_lev_constraints = iris.AttributeConstraint(STASH='m01s00i408') 
q_lev_constraint = iris.Constraint(model_level_number=load_70_levels)

temp_con = iris.Constraint(name='air_temperature') & q_lev_constraint
press_con = iris.Constraint(name='air_pressure') & p_lev_constraints  # add & q_lev_constraint if needed


T_cube = iris.load_cube(fname, temp_con)
T_cube.convert_units('celsius')
q_cube = iris.load_cube(fname,'specific_humidity' & q_lev_constraint)
p_cube = iris.load_cube(fname, press_con)
p_cube.convert_units('hectopascal')

# print(T_cube)

p_arr = np.asarray(p_cube.data[t,:,10,10]) 
T_arr = np.asarray(T_cube.data[t,:,10,10])
q_arr = np.asarray(q_cube.data[t,:,10,10])
dpt = mpcalc.dewpoint_from_specific_humidity(p_arr * units.hectopascal, q_arr)
dpt_arr = np.asarray(dpt)

 # Configure tephi
tephi.MIN_THETA = -50
tephi.MAX_PRESSURE = 1150
tephi.ISOBAR_SPEC = [(50, None)]
tephi.MIN_WET_ADIABAT = -16
tephi.MAX_WET_ADIABAT = 64
tephi.WET_ADIABAT_FIXED = list(range(-16, 64, 4))
tephi.WET_ADIABAT_LINE.update({'color': 'red', 'linewidth': 1, 'linestyle': '-'})
tephi.WET_ADIABAT_TEXT.update({'color': 'red'})
tephi.MIXING_RATIO_LINE.update({'color': 'magenta', 'linewidth': 1, 'linestyle': '--'})
tephi.MIXING_RATIO_TEXT.update({'color': 'magenta'})
    
# Create tephigram
anchor_defn = [(1050, -10), (310, -10)]
tpg = tephi.Tephigram(isotherm_locator=10, dry_adiabat_locator=10, anchor=anchor_defn)
    
data = zip(p_arr, T_arr)
data2 = zip(p_arr, dpt_arr)
tpg.plot(data, label = 'Temperature', c='blue')
tpg.plot(data2, label = 'Dewpoint', c='green')
plt.show()


