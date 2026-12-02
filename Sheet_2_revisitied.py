# %% 1. Import data
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import geopandas as gpd
import matplotlib.dates as mdates

#catchment = pd.read_csv('C:/Users/maxim/OneDrive/Documents/4. Master_Bern/Mountain_Hydrology/2109/2109/2109_daily_data_Q_P_T_ET_PET_SWE.csv')
#glacier_mass = pd.read_csv('C:/Users/maxim/OneDrive/Documents/4. Master_Bern/Mountain_Hydrology/2109/2109/2109_annual_data_glaciermass_landcovertypes.csv')
glacier_mass = pd.read_csv('Data/2109_annual_data_glaciermass_landcovertypes.csv')
catchment = pd.read_csv('Data/2109_daily_data_Q_P_T_ET_PET_SWE.csv')

catchment_situation = gpd.read_file('C:/Users/maxim/OneDrive/Documents/4. Master_Bern/Mountain_Hydrology/2109/2109/2109_catchment_shapefile.shp')
area_m2 = catchment_situation.geometry.area.iloc[0]
print(f"Catchment area: {area_m2 / 1_000_000:.2f} km²")

catchment.columns
print(glacier_mass.head())

#%% data preparation
catchment['date'] = pd.to_datetime(catchment['date'])
catchment['day_of_year'] = (
    catchment['date'].dt.dayofyear
    - (catchment['date'].dt.is_leap_year &
       (catchment['date'].dt.month > 2)))

swe_seasonal = catchment.groupby('day_of_year')['swe_obs(mm)'].mean()
q_seasonal = catchment.groupby('day_of_year')['discharge_spec_obs(mm/d)'].mean()

days_365 = range(1,366)
swe_seasonal = swe_seasonal.reindex(days_365)
q_seasonal = q_seasonal.reindex(days_365)

swe_melt = (swe_seasonal.shift(1) - swe_seasonal).clip(lower=0).fillna(0)

swe_melt.loc[245:246] = 0

peak_swe_per_year = catchment.groupby(
    catchment['date'].dt.year)['swe_obs(mm)'].max()

year_high = peak_swe_per_year.idxmax()
year_low = peak_swe_per_year.idxmin()

print(f"Year with most snow: {year_high} ({peak_swe_per_year[year_high]:.1f} mm)")
print(f"Year with least snow: {year_low} ({peak_swe_per_year[year_low]:.1f} mm)")

x_dates = pd.to_datetime('2001-01-01') + pd.to_timedelta(np.arange(365), unit='D')


#%% Plot SWE & discharge
fig, ax1 = plt.subplots(figsize = (10, 5))
ax1.plot(x_dates, q_seasonal, color = 'red', label = 'mean discharge')
#ax1.fill_between(x_dates, q_seasonal, color='red', alpha=0.2)
ax1.set_xlabel('Month')
ax1.set_ylabel('Discharge (mm/day)')
ax1.tick_params(axis='y')

ax2 = ax1.twinx()
ax2.plot(x_dates, swe_seasonal, color = 'blue', label = 'mean swe')
#ax2.fill_between(x_dates, swe_seasonal, color='lightblue', alpha=0.2)
ax2.set_ylabel('SWE (mm)')
ax2.tick_params(axis='y')

ax1.xaxis.set_major_locator(mdates.MonthLocator())
ax1.xaxis.set_major_formatter(mdates.DateFormatter('%b'))

ax1.grid()
ax1.set_title('Seasonal Discharge and SWE Decrease')

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2)

plt.show()

#%% Plot SWE decrease & discharge
fig, ax1 = plt.subplots( figsize = (10, 5))

ax1.plot(x_dates, q_seasonal, color = 'navy', label = 'Mean daily specific discharge')
ax1.plot(x_dates, swe_melt, color = 'red', label = 'Daily decrease in mean SWE')
ax1.fill_between(x_dates, swe_melt, color='red', alpha=0.2)

ax1.set_xlabel('Month')
ax1.set_ylabel('Discharge (mm/d) / SWE decrease (mm/d)')
ax1.tick_params(axis='y')

ax1.xaxis.set_major_locator(mdates.MonthLocator())
ax1.xaxis.set_major_formatter(mdates.DateFormatter('%b'))

ax1.grid()
ax1.set_title('Seasonal Relationship Between Discharge and Snowpack Depletion')
ax1.legend()

plt.show()

# %% 4. DEBIT SAISONNIER VS FONTE DE NEIGE
catchment_clean = catchment.copy()

# Remove February 29

# Correct day of year for leap years
catchment_clean['day_of_year'] = (
        catchment_clean['date'].dt.dayofyear
        - (catchment_clean['date'].dt.is_leap_year &
           (catchment_clean['date'].dt.month > 2)))

days_365 = range(1, 366)
swe_seasonal = (                                               # Mean seasonal cycle of SWE storage
    catchment_clean.groupby('day_of_year')['swe_obs(mm)']      # Group cleaned SWE by day of year
    .mean()                                                    # Calculate daily mean across all years
    .reindex(days_365))                                      # Reindex to exactly 365 days

q_seasonal = (
    catchment_clean.groupby('day_of_year')['swe_obs(mm)']
    .mean()
    .reindex(days_365))

swe_melt = (
    (swe_seasonal.shift(1) - swe_seasonal)
    .fillna(0)
    .clip(lower=0))
swe_melt.loc[245:246] = 0
x_dates = pd.to_datetime('2001-01-01') + pd.to_timedelta(np.arange(365), unit='D') # Create month display axis

fig, ax = plt.subplots(figsize=(10, 5))                          # Initialize figure and axis

ax.plot(x_dates, q_seasonal.values, color='navy', label='Mean Discharge (Q)')             # Plot Q curve
ax.plot(x_dates, swe_melt.values, color='crimson', label='Mean daily decrease in SWE')           # Plot SWE melt curve
ax.fill_between(x_dates, 0, swe_melt.values, color='crimson', alpha=0.2)                  # Shade snowmelt area

ax.xaxis.set_major_locator(mdates.MonthLocator())              # Major tick every month
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b'))       # Display month labels (Jan, Feb, Mar...)

ax.set_xlabel('Month')
ax.set_ylabel('Flux (mm/day)')
ax.grid()
ax.set_title('Seasonal Streamflow Discharge vs. daily SWE decrease')
ax.legend()

plt.show()

# %% 5. FRACTION DU DEBIT : PREMIERE VERSION (glacier = masse moyenne)
glacier_mass_MT_yr = (glacier_mass['glac_mass_ch(Mt)'].mean())

# A) Glacier : MT/an -> mm/an puis mm/jour
glacier_mm_yr = (glacier_mass_MT_yr * 1000) / (area_m2/1000000)  # Conversion en mm/an
glacier_mm_day = glacier_mm_yr / 365.0  # Conversion en mm/jour

# B) Neige (SWE) : Somme annuelle de la fonte quotidienne (mm/an)
# melt_seasonal est la serie de fonte quotidienne calculee précédemment (mm/jour)
swe_melt_mm_yr = swe_melt.sum()  # Cumul annuel de la fonte de neige (mm/an)
swe_melt_mm_day = (swe_melt_mm_yr / 365.0)  # Moyenne journaliere de la fonte de neige

# C) Débit (Q) : Cumul annuel du débit mesuré (mm/an)
q_annual_mm_yr = (q_seasonal.sum())  # Cumul annuel du debit specifique Q (mm/an)
q_annual_mm_day = q_annual_mm_yr / 365.0  # Debit moyen annuel en mm/jour

pct_glacier = (glacier_mm_yr / q_annual_mm_yr) * 100.0  # Part de la glace (%)
pct_snow = pct_snow = (swe_melt_mm_yr / q_annual_mm_yr) * 100.0  # Part de la neige (%)
pct_rain_other = max(0, 100.0 - pct_snow - pct_glacier)  # Part des pluies / nappes (%)

print('=== Annual contribution to discharge ===')  # Entete
print(f'Glacier Melt : {glacier_mm_yr:.1f} mm/an  ({glacier_mm_day:.2f}'f' mm/d)  --> {pct_glacier:.1f}%')  # Affichage glace
print(f'Snow Melt    : {swe_melt_mm_yr:.1f} mm/an  ({swe_melt_mm_day:.2f}' f' mm/d)  --> {pct_snow:.1f}%')  # Affichage neige
print(f'Total Q      : {q_annual_mm_yr:.1f} mm/an  ({q_annual_mm_day:.2f} mm/d)' '  --> 100.0%')  # Affichage Q total


# %% 6. VERIFICATION DES VALEURS
print("Catchment area:", area_m2 / 1e6, "km²")

print("\nGlacier mass data:")
print(glacier_mass['glac_mass_ch(Mt)'].describe())

print("\nMean glacier mass change:")
print(glacier_mass_MT_yr, "Mt")

print("\nAnnual glacier contribution:")
print(glacier_mm_yr, "mm/year")

print("\nAnnual discharge:")
print(q_annual_mm_yr, "mm/year")


# %% 7. FRACTION DU DEBIT : VERSION CORRIGEE (glacier = perte de masse annuelle)
glacier_mass['mass_change'] = glacier_mass['glac_mass_ch(Mt)'].diff()
mean_mass_change = glacier_mass['mass_change'].mean()
glacier_loss_MT_yr = -mean_mass_change

glacier_mm_yr = (glacier_loss_MT_yr * 1000) / (area_m2 / 1e6)
glacier_mm_day = glacier_mm_yr / 365.0


glacier_mass_MT_yr = (glacier_mass['glac_mass_ch(Mt)'].mean())


# B) Neige (SWE) : Somme annuelle de la fonte quotidienne (mm/an)
# melt_seasonal est la serie de fonte quotidienne calculee précédemment (mm/jour)
swe_melt_mm_yr = swe_melt.sum()  # Cumul annuel de la fonte de neige (mm/an)
swe_melt_mm_day = (swe_melt_mm_yr / 365.0)  # Moyenne journaliere de la fonte de neige

# C) Débit (Q) : Cumul annuel du débit mesuré (mm/an)
q_annual_mm_yr = (q_seasonal.sum())  # Cumul annuel du debit specifique Q (mm/an)
q_annual_mm_day = q_annual_mm_yr / 365.0  # Debit moyen annuel en mm/jour

pct_glacier = (glacier_mm_yr / q_annual_mm_yr) * 100
pct_snow = pct_snow = (swe_melt_mm_yr / q_annual_mm_yr) * 100.0  # Part de la neige (%)
pct_rain_other = max(0, 100.0 - pct_snow - pct_glacier)  # Part des pluies / nappes (%)



print('=== Annual contribution to discharge ===')  # Entete
print(f'Glacier Melt : {glacier_mm_yr:.1f} mm/an  ({glacier_mm_day:.2f}'f' mm/d)  --> {pct_glacier:.1f}%')  # Affichage glace
print(f'Snow Melt    : {swe_melt_mm_yr:.1f} mm/an  ({swe_melt_mm_day:.2f}' f' mm/d)  --> {pct_snow:.1f}%')  # Affichage neige
print(f'Total Q      : {q_annual_mm_yr:.1f} mm/an  ({q_annual_mm_day:.2f} mm/d)' '  --> 100.0%')  # Affichage Q total