import iris 
import matplotlib.pyplot as plt 
import math 
import numpy as np 
import tephi 
from metpy.units import units 
import metpy.calc as mpcalc 
import os
import calculate
from importlib import reload


def load_70_levels(cell):
    return cell > 0

# p_lev_constraints = iris.AttributeConstraint(STASH='m01s00i408') 
# q_lev_constraint = iris.Constraint(model_level_number=load_70_levels)

# temp_constraints = iris.Constraint(name='air_temperature') & q_lev_constraint
# press_constraints = iris.Constraint(name='air_pressure') & p_lev_constraints 

# def set_flags(fname, cubes):
#     root, ext = os.path.splitext(fname)





# def read_cubes(fname:str):
#     pressure_levels = True
#     cubes = iris.load(fname)
#     if pressure_levels:
#         temp_cube = iris.load_cube(fname, 'temperature_on_pressure_levels') #in K
#         pressure = temp_cube.coord('pressure')
#     else:
#         temp_cube = iris.load_cube(fname, temp_constraints) #in K
#         pressure = iris.load_cube(fname, press_constraints)
#     temp_cube.convert_units('celsius')
#     for c in cubes:
#         if c.long_name == "specific_humidity":
#             q_str = "specific_humidity"
#         else:
#             q_str = "relative_humidity"
#     q_cube = iris.load_cube(fname, q_str & q_lev_constraint) #be wary of specific vs relative (kg/kg)
#     pressure.convert_units('hectopascal')
#     return temp_cube, q_cube, pressure

# def targets(cube, lat_targ, long_targ):
#     lat_idx = np.argmin(np.abs(cube.coord('latitude').points - lat_targ)) #calculate desired latitude index
#     long_idx = np.argmin(np.abs(cube.coord('longitude').points - long_targ))
#     # t_idx = np.argmin(np.abs(cube.coord('time').points - time_targ)) #calculate desired longitude index
#     return lat_idx, long_idx

# def slice_vars(temp_cube, humidity_cube, pressure, lat_idx, long_idx):
#     T = temp_cube.data[:,lat_idx, long_idx] 
#     q = humidity_cube.data[:, lat_idx, long_idx] #extract specific humidity at all pressure levels
#     return T, q

# def manipulate_vals(T,pressure,q):
#     T_arr = np.asarray(T) * units.celsius #convert to Celsius and a numpy array
#     P = np.asarray(pressure.points) * units.hectopascal
#     q_arr = np.asarray(q) * units('kg/kg')
#     return T_arr, P, q_arr 

# def plot(T_arr, P, dewpoint):

#     # Configure tephi
#     tephi.MIN_THETA = -50
#     tephi.MAX_PRESSURE = 1150
#     tephi.ISOBAR_SPEC = [(50, None)]
#     tephi.MIN_WET_ADIABAT = -16
#     tephi.MAX_WET_ADIABAT = 64
#     tephi.WET_ADIABAT_FIXED = list(range(-16, 64, 4))
#     tephi.WET_ADIABAT_LINE.update({'color': 'red', 'linewidth': 1, 'linestyle': '-'})
#     tephi.WET_ADIABAT_TEXT.update({'color': 'red'})
#     tephi.MIXING_RATIO_LINE.update({'color': 'magenta', 'linewidth': 1, 'linestyle': '--'})
#     tephi.MIXING_RATIO_TEXT.update({'color': 'magenta'})
    
#     # Create tephigram
#     anchor_defn = [(1050, -10), (310, -10)]
#     tpg = tephi.Tephigram(isotherm_locator=10, dry_adiabat_locator=10, anchor=anchor_defn)
        
#     data = zip(np.asarray(P), np.asarray(T_arr))
#     data2 = zip(np.asarray(P), np.asarray(dewpoint))
#     tpg.plot(data, label = 'Temperature', c='blue')
#     tpg.plot(data2, label = 'Dewpoint', c='green')

# def main(fname, lat_targ, long_targ):
#     temp_cube, humidity_cube, pressure = read_cubes(fname)
#     lat_idx, long_idx = lat_long(temp_cube,lat_targ,long_targ)
#     T, q = slice_vars(temp_cube, humidity_cube, pressure, lat_idx, long_idx)
#     T_carr, P, q_arr = manipulate_vals(T, pressure, q)
#     dewpoint = mpcalc.dewpoint_from_specific_humidity(P, q_arr) #calculate specific humidity in C
#     plot(T_carr, P, dewpoint)
#     plt.title(f'Latitude {lat_targ}\u00B0C, longitude {long_targ}\u00B0C')
#     plt.show()



class Tephi:

    def __init__(self, fname:str, lat:float, long:float):
        self.fname = fname
        self.lat_targ = lat
        self.long_targ = long
        self.cubes = iris.load(fname)
        self.root, self.ext = os.path.splitext(fname)
        self.p_lev_constraints = iris.AttributeConstraint(STASH='m01s00i408') 
        self.q_lev_constraints = iris.Constraint(model_level_number=lambda cell: cell >0)
        self.q_str = 'specific_humidity'
        self.t_idx = 0
        print('waaaa')
        reload(calculate)

    def calc_latlong(self):
        
        self.lat_idx = np.argmin(np.abs(self.cubes[0].coord('latitude').points - self.lat_targ)) #calculate desired latitude index
        self.long_idx = np.argmin(np.abs(self.cubes[0].coord('longitude').points - self.long_targ))


    def set_flags(self):
        assert self.ext == '.nc' or '.cutout' or '.pp', "File must have an appropriate extension"
        if self.ext == '.cutout':
            self.UM_flag = True
            self.temp_str = "air_temperature"
            print('hmmm')
            self.temp_con = iris.Constraint(name=self.temp_str) & self.q_lev_constraints
            self.press_con = iris.Constraint(name='air_pressure') & self.p_lev_constraints
        else:
            self.UM_flag = False
            self.temp_str = "temperature_on_pressure_levels"
            self.temp_con = iris.Constraint(name=self.temp_str)

    def set_cubes(self):
        self.temp_cube = iris.load_cube(self.fname, self.temp_con)
        self.temp_cube.convert_units('celsius')
        if self.UM_flag:
            self.q_cube = iris.load_cube(self.fname, self.q_str & self.q_lev_constraints)
        else:
            self.q_cube = iris.load_cube(self.fname, self.q_str)
        self.q_cube.convert_units('kg/kg')
        if self.UM_flag:
            self.pressure = iris.load_cube(self.fname,self.press_con)
            self.pressure.convert_units('hectopascal')
            self.p_arr = np.asarray(self.pressure.data[self.t_idx, :, self.lat_idx, self.long_idx])# * units('hectopascal')
            self.T_arr = np.asarray(self.temp_cube.data[self.t_idx, :, self.lat_idx, self.long_idx]) 
            self.q_arr = np.asarray(self.q_cube.data[self.t_idx, :, self.lat_idx, self.long_idx])
        else:
            self.p_arr = np.asarray(self.temp_cube.coord('pressure').points)# * units('hectopascal')
            self.T_arr = np.asarray(self.temp_cube.data[:, self.lat_idx, self.long_idx])
            self.q_arr = np.asarray(self.q_cube.data[:, self.lat_idx, self.long_idx])

    def calculate_dpt(self):
        self.dpt = calculate.dewpoint_from_specific_humidity(self.p_arr, self.q_arr)
            

    def plot(self):
    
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
        self.tpg = tephi.Tephigram(isotherm_locator=10, dry_adiabat_locator=10, anchor=anchor_defn)
            
        data = zip(np.asarray(self.p_arr), np.asarray(self.T_arr))
        data2 = zip(np.asarray(self.p_arr), np.asarray(self.dpt))
        self.tpg.plot(data, label = 'Temperature', c='blue')
        self.tpg.plot(data2, label = 'Dewpoint', c='green')


if __name__ == "__main__":
    fname = './data/FastNet_O96_1_1_era5_era5_cds_20241012_00_120.nc'
    lat_targ = 87.5; long_targ = 2.5
    tephi = Tephi(fname,lat_targ,long_targ)
    tephi.calc_latlong()
    tephi.set_flags()


        




