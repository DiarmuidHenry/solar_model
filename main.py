from pathlib import Path
import pandas as pd
from datetime import datetime
from rich.console import Console
from rich.table import Table
from src.pvgis import get_hourly_pv
from src.solar import (
    combine_arrays,
    analyse_generation,
    calculate_average_monthly_generation
)
from src.charts import (
    plot_monthly_generation,
    plot_daily_generation,
    plot_specific_day_generation
)
from datetime import date
from src.system import (
    MPPT_EFFICIENCY,
    INVERTER_EFFICIENCY,
    BATTERY_CAPACITY_KWH,
    BATTERY_USABLE_CAPACITY_KWH,
    BATTERY_MAX_CHARGE_KW,
    BATTERY_MAX_DISCHARGE_KW,
    BATTERY_ROUND_TRIP_EFFICIENCY,
    INVERTER_MAX_POWER_KW,
    INTERVAL_HOURS,
)

# Full print rather than a truncated summary
FULL_PRINT = True

if FULL_PRINT == True:
    pd.set_option('display.max_rows', None)
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)
    pd.set_option('display.max_colwidth', None)

# Loss due to inefficiencies, in %
PVGIS_SYSTEM_LOSS = 14

# Property and roof details
LATITUDE = 54.208555
LONGITUDE = -8.515080
ROOF_TILT = 30    # degrees
EAST_FACING_PANELS = 10
WEST_FACING_PANELS = 12
PANEL_WATTAGE = 0.450    # kW

# East-facing panels
# Power in kW
EAST_POWER = EAST_FACING_PANELS * PANEL_WATTAGE
# East roof orientation (between +-180)
EAST_ASPECT = -78            

# West-facing panels
# Power in kW
WEST_POWER =  WEST_FACING_PANELS * PANEL_WATTAGE
# West roof orientation (between +-180)
WEST_ASPECT = 108


# Output folders
RAW_DATA_FOLDER = Path("data/raw")
RAW_DATA_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)

# Donwload East data
east = get_hourly_pv(
    latitude = LATITUDE,
    longitude = LONGITUDE,
    peak_power = EAST_POWER,
    aspect = EAST_ASPECT,
    angle = ROOF_TILT,
    loss = PVGIS_SYSTEM_LOSS
)
east.to_csv(
    RAW_DATA_FOLDER / "east_hourly.csv",
    index = False
)

# Donwload West data
west = get_hourly_pv(
    latitude = LATITUDE,
    longitude = LONGITUDE,
    peak_power = WEST_POWER,
    aspect = WEST_ASPECT,
    angle = ROOF_TILT,
    loss = PVGIS_SYSTEM_LOSS
)
west.to_csv(
    RAW_DATA_FOLDER / "west_hourly.csv",
    index = False
)

# Combine East and West data
solar = combine_arrays(
    east,
    west
)
solar.to_csv(
    RAW_DATA_FOLDER / "combined_hourly.csv",
    index=False
)

# Analyse generation
annual_generation, monthly_generation, daily_generation = analyse_generation(solar)


# Average generation per month
average_monthly_generation = (
    calculate_average_monthly_generation(
        daily_generation,
        monthly_generation
    )
)


console = Console()

def print_styled(df, decimals=3):

    if not FULL_PRINT:
        print(df.round(decimals))
        return

    table = Table()

    table.add_column("Index")

    for col in df.columns:
        table.add_column(str(col), justify="right")

    for i, (index, row) in enumerate(df.iterrows()):
        
        # Format index as date
        if isinstance(index, tuple) and len(index) == 3:
            year, month, month_name = index
            index = datetime(year, month, 1).strftime("%Y - %B")

        style = "on grey30" if i % 2 == 0 else "on grey7"

        table.add_row(
            str(index),
            *[f"{v:.{decimals}f}" if isinstance(v, (int, float)) else str(v)
              for v in row],
            style=style
        )

    console.print(table)

# # Plot monthly chart
# plot_monthly_generation(
#     monthly_generation
# )

# # Plot daily chart
# plot_daily_generation(
#     daily_generation
# )


# # Plot specific day chart. Example 01/07/23
# plot_specific_day_generation(
#     solar,
#     date(2020, 1, 1)
# )

# Print results
print("\nDownload complete!")

# print("\nEast data:")
# print(east.head())
# print("\nWest data:")
# print(west.head())

print("\nCombined data:")
print(solar.head())

print("\nAnnual generation:")
print_styled(annual_generation)

# print("\nMonthly generation:")
# print_styled(monthly_generation.round(3))

# print("\nDaily generation:")
# print_styled(daily_generation.round(3))

print("\nAverage daily generation for each month:")
print_styled(average_monthly_generation)