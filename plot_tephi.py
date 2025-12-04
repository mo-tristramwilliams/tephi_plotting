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
import argparse
# from VerPy.station import get_station


def load_70_levels(cell):
    return cell > 0

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("-f", "--filename",
                        required=True,
                        help="File containing cubes of profiles you would like to plot.")
    parser.add_argument("-l1", "--latitude",
                        required=True,
                        help="Desired latitude.")
    parser.add_argument("-l2", "--longitude",
                        required=True,
                        help="Desired longitude.")
    
    args = parser.parse_args()
    return args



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
        self.t_idx = 1

        reload(calculate)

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


    def calc_latlong(self):
        if self.UM_flag:  #can find a neater way to do this (read it from cube directly?)
            latlong_prefix = 'grid_'
        else:
            latlong_prefix = ''
        self.lat_idx = np.argmin(np.abs(self.cubes[0].coord(latlong_prefix+'latitude').points - self.lat_targ)) #calculate desired latitude index
        self.long_idx = np.argmin(np.abs(self.cubes[0].coord(latlong_prefix+'longitude').points - self.long_targ))
        self.lat = self.cubes[0].coord(latlong_prefix+'latitude').points[self.lat_idx]
        self.long = self.cubes[0].coord(latlong_prefix+'longitude').points[self.long_idx]

    def extract_time(self, cube):
        time_coord = cube.coord('time')
        self.time_points = time_coord.units.num2date(time_coord.points)
        self.date_strings = [dt.strftime('%d/%m/%Y %H:%M:%S') for dt in self.time_points]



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
        self.extract_time(self.temp_cube)
        plt.title(f'{self.date_strings[self.t_idx]}\n'
                  'Latitude: {:.2f} Longitude: {:.2f}'.format(self.lat,self.long))
        plt.show()

if __name__ == "__main__":
    # fname = './data/FastNet_O96_1_1_era5_era5_cds_20241012_00_120.nc'
    args = parse_args()
    print(args)
    # lat_targ = 87.5; long_targ = 2.5
    tephigram = Tephi(args.filename,float(args.latitude),float(args.longitude))
    tephigram.set_flags()    
    tephigram.calc_latlong()
    tephigram.set_cubes()
    tephigram.calculate_dpt()
    tephigram.plot()


        




