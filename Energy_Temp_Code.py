#========================================
#Import Packages
#========================================

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt
import seaborn as sns
from linearmodels.iv import IV2SLS
from linearmodels.panel import PanelOLS

#========================================
#Load Data/Create Variables
#========================================

phx = pd.read_csv("phoenix_heat_power.csv")

#log energy/peak
phx['logenergy'] = np.log(phx.energy_mwh)
phx['logpeak'] = np.log(phx.peak_mw)

#Indicators for 85+ and 115+ days
phx['indmaxcdd85'] = (phx.tmax_f >= 85).astype(int) 
phx['indmaxcdd115'] = (phx.tmax_f >= 115).astype(int) 

#regressors for 85+ and 115+ days
phx['maxregcdd85'] = (phx['tmax_f'] - 85).clip(lower=0)
phx['maxregcdd115'] = (phx['tmax_f'] - 115).clip(lower=0)

#========================================
#PRIMARY Results
#========================================

print('NAIVE OLS: \n')
naive = smf.ols('logenergy ~ tmax_f', data=phx).fit()
print(naive.summary())

print('PREFERRED OLS: \n')
preferred = smf.ols('logenergy ~ maxregcdd85 + weekend + C(month) + year', data=phx).fit()
print(preferred.summary())

#========================================
#SECONDARY Results
#========================================

print('NAIVE OLS: \n')
naive = smf.ols('logpeak ~ tmax_f * indmaxcdd115', data=phx).fit()
print(naive.summary())

print('DRAFT 1 OLS: \n')
draft2 = smf.ols('logpeak ~ maxregcdd115 + maxregcdd85 + weekend + C(month) + year', data=phx).fit()
print(draft2.summary())

#========================================
#Sensitivity Testing
#========================================

print('TEST 1: CDD85 BY AVERAGE VS MAX VS LONE \n')
phx['tavg']= (phx['tmax_f'] + phx['tmin_f'])/2
phx['avgcdd85'] = (phx['tavg'] >= 85).astype(int)

#indicator tests
avgindtest = smf.ols('logenergy ~ tmax_f * avgcdd85 + weekend + C(month) + year', data=phx).fit()
print(avgindtest.summary())
maxindtest = smf.ols('logenergy ~ tmax_f * indmaxcdd85 + weekend + C(month) + year', data=phx).fit()
print(maxindtest.summary())

#regressor tests
phx['avgregcdd85'] = (phx['tavg'] - 85).clip(lower=0)
regressortest = smf.ols('logenergy ~ avgregcdd85 + weekend + C(month) + year', data=phx).fit()
print(regressortest.summary())
maxregtest = smf.ols('logenergy ~ maxregcdd85 + weekend + C(month) + year', data=phx).fit()
print(maxregtest.summary())


print('TEST 2: MONTH * TMAX INTERACTION \n')
month_temp_test = smf.ols('logenergy ~ maxregcdd85 + weekend + year + C(month) * tmax_f', data = phx).fit()
print(month_temp_test.summary())
month_temp_test2 = smf.ols('logenergy ~ maxregcdd85 + weekend + year + C(month)', data = phx).fit()
print(month_temp_test2.summary())


print('TEST 3: SRP V APS \n')
aps = phx[phx['utility'] == 'AZPS'].copy()
srp = phx[phx['utility'] == 'SRP'].copy()

SRP = smf.ols('logenergy ~ maxregcdd85 + weekend + C(month) + year', data = srp).fit()
print(SRP.summary())
APS = smf.ols('logenergy ~ maxregcdd85 + weekend + C(month) + year', data = aps).fit()
print(APS.summary())

phx['srp'] = (phx['utility'] == 'SRP').astype(int)
SRP_v_APS = smf.ols('logenergy ~ maxregcdd85 + weekend + C(month) + year + srp', data = phx).fit()
print(SRP_v_APS.summary())


print('TEST 3: FIXED EFFECTS & FIRST DIFFERENCING \n')
phx['date'] = pd.to_datetime(phx['date'])
panel = phx.set_index(['utility', 'date'])

fe2 = PanelOLS.from_formula(
    'logenergy ~ maxregcdd85 + weekend + C(month) + year + EntityEffects',
    data=panel
).fit()
print(fe2)

maxregtest = smf.ols('logenergy ~ maxregcdd85 + weekend + C(month) + year', data=phx).fit()
print(maxregtest.summary())

#========================================
#Scatterplots
#========================================

#Peak Demand
phx.plot.scatter(x = 'tmax_f', y ='peak_mw', color = 'blue')
plt.show()

#Total demand
ax = phx.plot.scatter(x='tmax_f', y='energy_mwh', color='red')
b = np.polyfit(phx['tmax_f'], phx['energy_mwh'], deg=1)
xs = np.linspace(phx['tmax_f'].min(), phx['tmax_f'].max(), 100)
ax.plot(xs, np.polyval(b, xs), color='black', linewidth=2)

plt.show()

#SRP vs APS demand
aps = phx[phx['utility'] == 'AZPS']
srp = phx[phx['utility'] == 'SRP']

#APS chart
fig, ax = plt.subplots()
ax.scatter(aps['tmax_f'], aps['energy_mwh'], color='red', alpha=0.3, s=10)

b_aps = np.polyfit(aps['tmax_f'], aps['energy_mwh'], deg=1)
xs_aps = np.linspace(aps['tmax_f'].min(), aps['tmax_f'].max(), 100)
ax.plot(xs_aps, np.polyval(b_aps, xs_aps), color='black', linewidth=2)

ax.set_title('APS: Energy Demand vs. Max Temperature')
ax.set_xlabel('tmax_f')
ax.set_ylabel('energy_mwh')
plt.show()

#SRP chart
fig, ax = plt.subplots()
ax.scatter(srp['tmax_f'], srp['energy_mwh'], color='blue', alpha=0.3, s=10)

b_srp = np.polyfit(srp['tmax_f'], srp['energy_mwh'], deg=1)
xs_srp = np.linspace(srp['tmax_f'].min(), srp['tmax_f'].max(), 100)
ax.plot(xs_srp, np.polyval(b_srp, xs_srp), color='black', linewidth=2)

ax.set_title('SRP: Energy Demand vs. Max Temperature')
ax.set_xlabel('tmax_f')
ax.set_ylabel('energy_mwh')
plt.show()



