"""EV bus sandbox: one electric school bus + one bidirectional charger. NOT in baseline; no REopt.
Run: python build_ev_bus_sandbox.py  -> ev_bus_sandbox.xlsx (formulas); then LibreOffice recalc caches values."""
import openpyxl
from openpyxl.styles import Font, PatternFill

wb = openpyxl.Workbook()
ws = wb.active; ws.title = "Inputs"
inp = PatternFill("solid", fgColor="FFF2CC"); bold = Font(bold=True)
ws["A1"] = "EV bus sandbox (single bus + bidirectional charger) - NOT in baseline, no REopt"; ws["A1"].font = Font(bold=True, size=13)
ws["A2"] = "Yellow = input. Article figures verified against PDF copy of the EESI page (supplied by Gavin, revenue/sources/EESI_electric_school_buses_Colorado_2022-01-26.pdf)."
hdr = ["Input", "Value", "Unit", "Set by", "Source", "Verified"]
for i, h in enumerate(hdr, 1): ws.cell(3, i, h).font = bold
EESI = "https://www.eesi.org/articles/view/new-electric-school-buses-in-colorado-provide-safer-cleaner-cheaper-rides"
rows = [
 ("Diesel fuel cost", 0.43, "$/mi", "Gavin (article): \"cost of fueling ... about $0.43 per mile for a comparable diesel bus\"", EESI, "YES - PDF copy (fuel only)"),
 ("EV fuel (electricity) cost", 0.16, "$/mi", "Gavin (article): West Grand bus \"about $0.16 per mile\"", EESI, "YES - PDF copy (fuel only)"),
 ("Maintenance savings (EV vs diesel)", 0, "$/mi", "Placeholder: article gives no maintenance $/mi (only says O&M costs are \"much lower\")", EESI, "YES - none stated; 0 until Gavin sets"),
 ("Net savings per mile", "=B4-B5+B6", "$/mi", "Derived", "", "n/a"),
 ("Annual miles", 12000, "mi/yr", "Sandbox assumption (~12,000 mi/bus/yr cited by School Bus Fleet / EPA-DOE; range 12k-15k EDF/AFDC)", "https://www.schoolbusfleet.com/10010279/why-miles-matter", "NO - seen in search results, page not fetched"),
 ("EV bus price", 400000, "$", "Gavin (article): bus \"cost $400,000, or nearly twice the cost of a diesel bus\"", EESI, "YES - PDF copy"),
 ("Bidirectional charger installed cost", 50000, "$", "UNSOURCED PLACEHOLDER - Gavin to set", "Article gives no charger price (La Plata used $210,000 grants + utility funds for bus + bidirectional charger); none found (resources.org says V2G fast charger premium can exceed $100k incl. grid upgrades; not fetched)", "NO"),
 ("Incentives (EPA CSB, CO programs)", 0, "$", "Default 0 - Gavin to decide", "", "n/a"),
 ("Operating life", 20, "yr", "Gavin (article): \"20-year expected lifetime\"", EESI, "YES - PDF copy"),
 ("Discount rate", 0.05, "", "Gavin standing rule", "https://www.municipalbonds.com/news/2025/09/23/school-district-bonds-rally-as-federal-funding-cliff-approaches/", "Per project log"),
 ("Annual V2G / DR value", 0, "$/yr", "Default 0 - not modeled", "", "n/a"),
 ("Savings escalation", 0, "%/yr", "Default 0 (flat, real)", "", "n/a"),
 ("Avoided diesel bus purchase", 0, "$", "Default 0 per Gavin spec (full $400k as capex). Article: EV-diesel delta = $140,000 (La Plata quote), i.e. implied diesel bus ~$260k", EESI, "YES - $140k delta quoted; implied $260k is derived"),
]
for r, row in enumerate(rows, 4):
    for c, v in enumerate(row, 1):
        cell = ws.cell(r, c, v)
        if c == 2 and r != 7: cell.fill = inp
ws["B13"].number_format = "0.0%"; ws["B15"].number_format = "0.0%"; ws["B16"].number_format = "$#,##0"
ws["A17"] = "Net capex"; ws["B17"] = "=B9+B10-B11-B16"
ws["A18"] = "Annual net benefit (yr 1)"; ws["B18"] = "=B7*B8+B14"
ws["A19"] = "NPV @ discount rate"; ws["B19"] = "=CashFlow!E26"
ws["A20"] = "Simple payback (yrs) = net capex / yr-1 benefit"; ws["B20"] = '=IF(B18>0,B17/B18,"never")'
ws["A21"] = "Payback within life?"; ws["B21"] = '=IF(ISNUMBER(B20),IF(B20<=B12,"yes","NO - exceeds life"),"NO")'
for r in range(17, 22): ws.cell(r, 1).font = bold
for r in (17, 18, 19): ws.cell(r, 2).number_format = '$#,##0'
ws["B20"].number_format = "0.0"
ws["A23"] = "V2G note: bus battery size (kWh) and charger kW not verified from the article; no dispatch modeled."
for col, w in zip("ABCDEF", (44, 14, 8, 55, 70, 45)): ws.column_dimensions[col].width = w

cf = wb.create_sheet("CashFlow")
for i, h in enumerate(["Year", "Capex", "Savings (fuel+maint)", "V2G/DR", "Net cash flow", "Discount factor", "PV", "Cumulative"], 1):
    cf.cell(1, i, h).font = bold
# rows 2..22 = years 0..20; E26 NPV
for y in range(0, 21):
    r = y + 2
    cf.cell(r, 1, y)
    cf.cell(r, 2, "=-Inputs!B17" if y == 0 else 0)
    cf.cell(r, 3, 0 if y == 0 else f"=IF(A{r}<=Inputs!$B$12,Inputs!$B$7*Inputs!$B$8*(1+Inputs!$B$15)^(A{r}-1),0)")
    cf.cell(r, 4, 0 if y == 0 else f"=IF(A{r}<=Inputs!$B$12,Inputs!$B$14,0)")
    cf.cell(r, 5, f"=B{r}+C{r}+D{r}")
    cf.cell(r, 6, f"=1/(1+Inputs!$B$13)^A{r}")
    cf.cell(r, 7, f"=E{r}*F{r}")
    cf.cell(r, 8, f"=E{r}" if y == 0 else f"=H{r-1}+E{r}")
    for c in (2, 3, 4, 5, 7, 8): cf.cell(r, c).number_format = '$#,##0'
    cf.cell(r, 6).number_format = "0.0000"
cf["D26"] = "NPV"; cf["E26"] = "=SUM(G2:G22)"; cf["E26"].number_format = '$#,##0'
cf["D26"].font = bold
cf["A24"] = "Note: cash flow covers years 0-20; years beyond Inputs!B12 contribute 0 (life is an input up to 20)."

sn = wb.create_sheet("Sensitivity")
sn["A1"] = "NPV vs charger cost and $/mi savings (live formulas; annuity form, flat savings, V2G=0 if B14=0)"; sn["A1"].font = bold
sn["A3"] = "Savings $/mi \\ Charger $"
chargers = [0, 50000, 100000]; saves = [0.27, 0.30, 0.45, 0.60]
for j, ch in enumerate(chargers): sn.cell(3, 2 + j, ch).number_format = '$#,##0'
for i, s in enumerate(saves):
    sn.cell(4 + i, 1, s)
    for j in range(len(chargers)):
        col = "BCD"[j]
        sn.cell(4 + i, 2 + j, f"=-(Inputs!$B$9+{col}$3-Inputs!$B$11)+($A{4+i}*Inputs!$B$8+Inputs!$B$14)*(1-(1+Inputs!$B$13)^-Inputs!$B$12)/Inputs!$B$13").number_format = '$#,##0'
        # escalation ignored in sensitivity
sn["A9"] = "Sensitivity ignores escalation (B15) and assumes avoided diesel purchase = 0 (B16)."
sn["A11"] = "Case: avoided diesel bus purchase = $260,000 (400k - 140k article delta); NPV by charger cost"; sn["A11"].font = bold
for j, ch in enumerate(chargers):
    col = "BCD"[j]
    sn.cell(12, 2 + j, f"={col}3").number_format = '$#,##0'
    sn.cell(13, 2 + j, f"=-(Inputs!$B$9+{col}3-Inputs!$B$11-260000)+(Inputs!$B$7*Inputs!$B$8+Inputs!$B$14)*(1-(1+Inputs!$B$13)^-Inputs!$B$12)/Inputs!$B$13").number_format = '$#,##0'
sn["A13"] = "NPV"
sn["A14"] = "Break-even $/mi savings (charger $50k, avoided diesel $260k)"
sn["B14"] = "=(Inputs!$B$9+50000-Inputs!$B$11-260000)*Inputs!$B$13/(1-(1+Inputs!$B$13)^-Inputs!$B$12)/Inputs!$B$8"
sn["B14"].number_format = "$0.00"
for col in "ABCD": sn.column_dimensions[col].width = 26
wb.save("ev_bus_sandbox.xlsx")
