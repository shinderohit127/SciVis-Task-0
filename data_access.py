import OpenVisus as ov
import numpy as np
import os

# CONSTANTS
MODELS = [
    "ACCESS-CM2",
    "CanESM5",
    "CESM2",
    "CMCC-CM2-SR5",
    "EC-Earth3",
    "GFDL-ESM4",
    "INM-CM5-0",
    "IPSL-CM6A-LR",
    "MIROC6",
    "MPI-ESM1-2-HR",
    "MRI-ESM2-0",
]

# SSP2-4.5 = "middle of the road"
# SSP5-8.5 = worst-case/fossil-fueled
SCENARIOS = ["ssp245", "ssp585"]

VARIABLES = ["tas", "tasmin", "tasmax", "pr", "hurs", "rsds", "rlds", "sfcWind"]

CACHE_DIR = "./cache"

# LATS = np.linspace(-60, 90, 600)
# LONS = np.linspace(0, 359.75, 1440)
# LATS = np.linspace(-60, 90, 600)
# # LONS = np.linspace(-180, 179.75, 1440)
# LONS = np.linspace(-180, 179.75, 1440)

LATS = np.linspace(-60, 90, 600)
LONS = np.linspace(-180, 179.75, 1440)


# DB connection
DB = ov.LoadDataset("http://atlantis.sci.utah.edu/mod_visus?dataset=nex-gddp-cmip6&cached=arco")

#print(DB.getFields())

def get_field_name(variable, model, scenario):
    # format: {var}_day_{model}_{scenario}_r1i1p1f1_gn 
    return f"{variable}_day_{model}_{scenario}_r1i1p1f1_gn"


def year_day_to_timestep(year, day_of_year):
    return year * 365 + day_of_year


def get_data(variable, model, scenario, year, day_of_year):
    # fetch one day of global 2D data
    field = get_field_name(variable, model, scenario)
    timestep = year_day_to_timestep(year, day_of_year)
    data = DB.read(field=field, time=timestep)
    # return data
    return np.flip(data, axis=1)
	
def kelvin_to_celsius(data):
    return data - 273.15

# annual mean calculation
MID_MONTH_DAYS = [15, 46, 74, 105, 135, 166, 196, 227, 258, 288, 319, 349]


def get_annual_mean(variable, model, scenario, year, n_samples=12):
    samples = MID_MONTH_DAYS[:n_samples]
    
    stack = []
    for doy in samples:
        try:
            d = get_data(variable, model, scenario, year, doy)
            stack.append(d)
        except Exception as e:
            pass
    
    if len(stack) == 0:
        return None
    
    # nanmean as some grid cells have NaN
    return np.nanmean(np.array(stack), axis=0)


# testing caching everything locally as .npy
def cache_save(name, array):
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, f"{name}.npy")
    np.save(path, array)


def cache_load(name):
    path = os.path.join(CACHE_DIR, f"{name}.npy")
    if os.path.exists(path):
        return np.load(path)
    return None