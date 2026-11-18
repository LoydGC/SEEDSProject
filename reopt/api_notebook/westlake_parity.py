import sys, json
sys.path.insert(0,'/mnt/project-files/reopt/api_notebook')
import reopt_client as rc
sc={
 "Site":{"latitude":39.65,"longitude":-104.98},
 "ElectricLoad":{"doe_reference_name":"SecondarySchool","annual_kwh":1471680},
 "ElectricTariff":{"urdb_label":"69bdaaa62fd47e7aa2021d1b"},
 "PV":{"installed_cost_per_kw":1772,"om_cost_per_kw":18,"min_kw":500,"max_kw":800,"array_type":1,"tilt":20,"dc_ac_ratio":1.2,
       "federal_itc_fraction":0.3,"macrs_option_years":5,"macrs_bonus_fraction":1.0},
 "ElectricStorage":{"installed_cost_per_kw":527,"installed_cost_per_kwh":278,"installed_cost_constant":0,"om_cost_fraction_of_installed_cost":0.04,
       "replace_cost_per_kw":0,"replace_cost_per_kwh":0,"replace_cost_constant":0,"total_itc_fraction":0.3,"macrs_option_years":5,"macrs_bonus_fraction":1.0},
 "Financial":{"analysis_years":25,"offtaker_discount_rate_fraction":0.0624,"offtaker_tax_rate_fraction":0.26,"elec_cost_escalation_rate_fraction":0.0166,"om_cost_escalation_rate_fraction":0.025},
}
if len(sys.argv)>1: sc['ElectricTariff']={"urdb_label":sys.argv[1]}
res=rc.run(sc,interval=5)
json.dump(res,open('westlake_parity_raw.json','w'))  # contains no key; gitignore if large
print(json.dumps(rc.summarize(res),indent=1))
o=res['outputs']; print(o['ElectricLoad'].get('annual_calculated_kwh'), max(o['ElectricLoad']['load_series_kw']), o['PV'].get('year_one_energy_produced_kwh'), o['PV'].get('lcoe_per_kwh'))
print(o['Financial'].get('simple_payback_years'), o['Financial'].get('internal_rate_of_return'), o['ElectricTariff']['year_one_bill_before_tax'], o['ElectricTariff'].get('year_one_bill_before_tax_bau'))
