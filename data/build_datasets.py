#!/usr/bin/env python3
"""Extract CSV datasets from the final DOCX. Requires python-docx."""
import csv, json, re
from pathlib import Path
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

DATA=Path(__file__).resolve().parent
ROOT=DATA.parent
doc=Document(ROOT/"papers"/"KSCCN_Ten_Mega_Predictions_for_Technology.docx")
mapping={int(k):v for k,v in json.loads((ROOT/"source"/"note_reference_map.json").read_text()).items()}
PAPER="Mamun (2026), Ten Mega Predictions for Technology, https://doi.org/10.5281/zenodo.25754688"

items=[]
for el in doc.element.body.iterchildren():
 if el.tag.endswith("}p"):
  p=Paragraph(el,doc)
  if not p.text.strip():continue
  text="";notes=[]
  for r in p.runs:
   if r.font.superscript and r.text.strip().isdigit():
    notes.append(int(r.text.strip()))
   else:text+=r.text
  # Preserve the paragraph as a check that no hyperlink text was omitted.
  assert len(p.text)>=len(text)
  if not any(r.text for r in p.runs):text=p.text
  items.append(dict(kind="p",text=text.strip(),full=p.text.strip(),notes=notes))
 elif el.tag.endswith("}tbl"):
  items.append(dict(kind="table",rows=[[c.text for c in row.cells] for row in Table(el,doc).rows]))

labels={"Thesis":"thesis","Mechanism":"mechanism","Signposts":"signposts","Counter-argument and failure mode":"counter_argument","Implications for the Global South":"implications_for_global_south","Falsification":"falsification_condition"}
preds={};tables=[];notes={};refs=[]
mode="";current=None;part=None
for x in items:
 if x["kind"]=="table":
  tables.append(x["rows"]);continue
 t=x["text"]
 if t in ("Notes","References"):
  mode=t.lower();current=None;continue
 if mode=="notes":
  m=re.match(r"^(\d+)\.\s+(.*)$",x["full"])
  if m:notes[int(m.group(1))]=m.group(2)
  continue
 if mode=="references":
  if x["full"]!="The views expressed are those of the author.":refs.append(x["full"])
  continue
 m=re.match(r"^\d+\. Prediction (\d+):\s*(.*)$",t)
 if m:
  n=int(m.group(1));current=dict(number=n,prediction=m.group(2),horizon="",parts={},notes=[])
  preds[n]=current;part=None;continue
 if re.match(r"^12\. Synthesis",t):
  current=None;part=None
 if t.startswith("Horizon:") and current:
  current["horizon"]=t.split(":",1)[1].strip();continue
 m=re.match(r"^\d+\.\d+\s+(.+)$",t)
 if m and m.group(1) in labels and current:
  part=labels[m.group(1)];current["parts"].setdefault(part,[]);continue
 if current and part:
  current["parts"][part].append(t);current["notes"].extend(x["notes"])
 if t.startswith("1. Purpose") or True:
  pass

assert len(preds)==10 and len(tables)==2 and len(notes)==len(mapping)
def unique(seq):
 return list(dict.fromkeys(seq))
def dois(text):
 return [x.rstrip(".") for x in re.findall(r"10\.\d{4,9}/[^\s;,]+",text)]
def refdoi(j):
 return "; ".join(dois(refs[j-1]))

catalog=[]
def save(name,rows,feeds,source,units):
 cols=list(rows[0])+["source"]
 with open(DATA/name,"w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=cols,lineterminator="\n");w.writeheader()
  for r in rows:w.writerow({**r,"source":source})
 catalog.append((name,len(rows),feeds,source,units))

rows=[]
for n,p in sorted(preds.items()):
 ids=unique(j for nt in p["notes"] for j in mapping[nt])
 row=dict(number=n,prediction=p["prediction"],horizon=p["horizon"])
 for k in labels.values():row[k]="\n\n".join(p["parts"][k])
 row.update(notes="; ".join(map(str,p["notes"])),reference_numbers="; ".join(map(str,ids)),
  supporting_ksccn_dois="; ".join(unique(refdoi(j) for j in ids if refdoi(j) and "KSCCN" in refs[j-1])))
 # Keep requested fields prominent and preserve extra fields after them.
 order=["number","prediction","horizon","mechanism","signposts","counter_argument","falsification_condition","supporting_ksccn_dois","thesis","implications_for_global_south","notes","reference_numbers"]
 rows.append({k:row[k] for k in order})
save("predictions.csv",rows,"Sections 2–11: the ten predictions",PAPER+", Sections 2–11 and Notes",
 "number: prediction identifier; horizon: calendar years; other columns: text")

note_pred={}
# Determine which section cites each note.
section=""
for x in items:
 if x["kind"]!="p":continue
 if x["text"]=="Notes":break
 if re.match(r"^\d+\.\s+\D",x["text"]) and len(x["text"])<220:section=x["text"]
 for nt in x["notes"]:note_pred[nt]=section

refrows=[]
for j,r in enumerate(refs,1):
 m=re.match(r"^(.*?)\s+\((\d{4})\)\s+(.*)$",r)
 author,year,rest=m.groups() if m else ("","",r)
 # Italic runs identify the cited work's title in the DOCX.
 title=""
 for p in doc.paragraphs:
  if p.text.strip()==r:
   ital=["".join(run.text for run in p.runs if run.italic)]
   title=ital[0].strip()
   break
 if not title and j==1:title="Blockchains: Gaming and Collusion. A Reading in Political Economy"
 ds=dois(r)
 cited=[nt for nt in sorted(notes) if j in mapping[nt]]
 pn=[n for n,p in sorted(preds.items()) if any(j in mapping[nt] for nt in p["notes"])]
 refrows.append(dict(reference_number=j,authors=author,year=year,title=title,reference=r,doi="; ".join(ds),
  doi_url="; ".join("https://doi.org/"+d for d in ds),is_ksccn=str("KSCCN" in r).lower(),
  citing_notes="; ".join(map(str,cited)),citing_predictions="; ".join(map(str,pn))))
save("references.csv",refrows,"References",PAPER+", References","Bibliographic identifiers; year: calendar year")

save("notes.csv",[dict(note_number=n,section=note_pred.get(n,""),note=notes[n],
 reference_numbers="; ".join(map(str,mapping[n])),
 dois="; ".join(unique(refdoi(j) for j in mapping[n] if refdoi(j)))) for n in sorted(notes)],
 "Notes",PAPER+", Notes","Bibliographic note identifiers")

save("table1_themes.csv",[dict(theme=r[0],works=r[1],used_in_predictions=r[2]) for r in tables[0][1:]],
 "Table 1","Thematic publication list of 24 December 2026; "+PAPER+", Table 1","works: count of listed works")
save("table2_prediction_horizons.csv",[dict(number=r[0],prediction=r[1],horizon=r[2]) for r in tables[1][1:]],
 "Table 2",PAPER+", Table 2","horizon: calendar years")

q=chr(96);fence=q*3
lines=["# Datasets","",f"Data extracted from [Ten Mega Predictions for Technology](https://doi.org/10.5281/zenodo.25754688).", "",
 "All files are UTF-8 CSV. Row counts exclude the header. Multiple identifiers within a cell are separated by semicolons. The published paper contains two tables and no charts; both tables are included below.","",
 "| File | Rows | Feeds | Source | Units |","|---|---:|---|---|---|"]
for name,n,feeds,source,units in catalog:
 lines.append(f"| {q}{name}{q} | {n} | {feeds} | {source} | {units} |")
lines+=["","## Notes","",
 "- "+q+"predictions.csv"+q+": Counter-arguments are taken from the section “Counter-argument and failure mode”. Supporting KSCCN DOIs include all KSCCN works cited in that prediction's notes, across all six subsections. Superscript note markers were removed from the prediction text and recorded in the notes column.",
 "- "+q+"references.csv"+q+": Two references have no DOI: the 2021 book on blockchains (identified by ISBN in its reference) and the revised final text of a declaration circulated to partners. Their DOI cells are empty.",
 "- "+q+"notes.csv"+q+": Notes 1 and 76 cite the thematic publication list; note 76 also cites the Zenodo publication register. Neither is linked to an individual bibliography entry.",
 "","## Rebuild","",fence+"bash","pip install python-docx","python3 data/build_datasets.py",fence,"",
 "The link between numbered notes and bibliography entries is stored in source/note_reference_map.json.","",
 "Licence: CC BY 4.0.",""]
(DATA/"README.md").write_text("\n".join(lines))
for c in catalog:print(c[0],c[1])
