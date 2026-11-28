import csv,json,urllib.request,io,math
from pathlib import Path
SOURCE="https://data.cms.gov/provider-data/sites/default/files/resources/78a50346fbe828ea0ce2837847af6a7c_1792599592/HCAHPS-Hospital.csv"
period="2025-12"
ids=["H_RECMND_DY","H_RECMND_PY","H_RECMND_DN","H_HSP_RATING_9_10","H_HSP_RATING_7_8","H_HSP_RATING_0_6","H_COMP_1_A_P","H_COMP_2_A_P","H_COMP_3_A_P","H_COMP_5_A_P","H_COMP_6_Y_P","H_COMP_8_A_P","H_COMP_9_A_P","H_CLEAN_HSP_A_P","H_SYMP_AFTER_Y_D_P"]
base=json.loads(Path("public/"+period+".json").read_text())
expected={h["id"]:h for rows in base.values() for h in rows}
scores={}
with urllib.request.urlopen(SOURCE,timeout=180) as response:
    for row in csv.DictReader(io.TextIOWrapper(response,encoding="utf-8-sig")):
        k=row["Facility ID"]; m=row["HCAHPS Measure ID"]
        if k not in expected or m not in ids or row["Start Date"]!="01/01/2025" or row["End Date"]!="12/31/2025": continue
        try: v=int(row["HCAHPS Answer Percent"])
        except ValueError: continue
        assert 0<=v<=100
        entry=scores.setdefault(k,{})
        assert m not in entry or entry[m]==v
        entry[m]=v
assert len(scores)==len(expected)==3940
for k,h in expected.items():
    assert all(m in scores[k] for m in ids),k
    assert [scores[k][m] for m in ids[:3]]==h["v"],k
keys=[ids[0],ids[3]]+ids[6:]
cols=[[scores[k][m] for k in expected] for m in keys]
def corr(a,b):
    am=sum(a)/len(a);bm=sum(b)/len(b)
    x=[v-am for v in a];y=[v-bm for v in b]
    return round(sum(i*j for i,j in zip(x,y))/math.sqrt(sum(i*i for i in x)*sum(j*j for j in y)),4)
matrix=[[corr(a,b) for b in cols] for a in cols]
assert abs(matrix[0][1]-.8981)<.0002,matrix[0][1]
out={"period":period,"source":SOURCE,"n":len(expected),"ratings":{k:[scores[k][m] for m in ids[3:6]] for k in expected},"correlations":matrix}
Path("public/experience-"+period+".json").write_text(json.dumps(out,separators=(",",":"))+"\n")
print("Validated",len(expected),"hospitals; outcome correlation",matrix[0][1])
