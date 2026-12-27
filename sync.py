from pathlib import Path
import re,json,markdown,subprocess,tempfile,datetime,sys,html
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parent
C=root/'cvs'
def read(p):return p.read_text(encoding='utf-8-sig')
def put(p,s):
 if not p.exists() or read(p)!=s:p.write_text(s,encoding='utf8')
master=next(C.glob('01-*.md'))
facts=read(master)
location=facts.splitlines()[1].strip()
degree=facts.split('## Education\n')[1].strip().splitlines()[0].removeprefix('- ')
assert location=='Alexandria and Cairo, Egypt' and degree=='Bachelor of Engineering – Electrical Engineering, Computer Engineering and Automatic Control, Tanta University, Egypt, 2000.'
roles="""Master Career Facts|Career reference|Enterprise technology,ERP,AI,Cloud
Principal Enterprise Solution Architect|Enterprise architecture|ERP,SAP S/4HANA,Oracle,.NET,Integration
Principal AI & Data Solutions Architect|AI and data architecture|LLMs,RAG,PyTorch,OCR,Power BI
AI & Cloud Technical Specialist|Cloud and AI solutions|Azure,AWS,GCP,AI,Microservices
Engineering & Platform Leadership|Engineering management|Team leadership,Release management,SaaS,Product strategy
Digital Transformation & AI Director|Industrial digital transformation|Industrial ERP,Warehousing,Automation,AI
Technical Solutions Director|Warehouse automation|Fulfillment,Salogi,Integration,REST APIs
General Manager|Technology solutions and smart products|Product strategy,CRM,Sales,Engineering leadership
Electronics Assembly Factory Manager|Electronics and smart devices transition|Inventory,ERP,Team leadership,Reporting
Electrical Products Factory Manager|Electrical manufacturing transition|Electrical engineering,ERP,Purchasing,Planning
DevSecOps & Platform Engineering Lead|Platform engineering|CI/CD,Azure,Docker,GitHub,GitLab,DevSecOps
AI & Enterprise Software Sales Engineer|Software sales engineering|ERP,SaaS,Demonstrations,Negotiation,Proposals
Senior AI Engineer – Conversational AI|Voice applications|Voice agents,CRM,LLMs,Appointment scheduling
Principal AI Architect|Enterprise RAG and intelligent automation|Agentic AI,RAG,LLMs,Document AI,n8n
Principal AI Pre-Sales Solutions Architect|AI pre-sales|Solution design,Gap analysis,Technical proposals,ERP,ما قبل البيع
Sales & Business Development Manager|إدارة المبيعات وتطوير الأعمال|مبيعات,مناقصات,نقليات,تحصيل,B2B
Sales & Business Development Manager|B2B contracting|ERP sales,Transport,Collections,Tenders
Lead AI Forward Deployed Engineer (FDE)|Customer-facing AI engineering and enterprise delivery|Agentic AI,LLMs,RAG,Enterprise integration,Python,C#,TypeScript,REST APIs,Azure,CI/CD,Model evaluation,Technical consulting""".splitlines()
keys='01 02 03 04 05 07 08 09 10 11 12 15S 15 16 16P 18A 18 19'.split()
paths=sorted(p for p in C.glob('*.md') if p.name[:2] not in ['06','13','14'])
assert len(paths)==len(keys)
from validate import guard
for item in paths:guard(read(item),item)
out=[]
for p,key,meta in zip(paths,keys,roles):
 title,spec,skills=meta.split('|')
 ar=p.stem.endswith('-AR')
 s=read(p)
 assert key[:2]==p.name[:2]
 if key!='01':
  s=re.sub(r'^Alexandria and Cairo, Egypt',location,s,count=1,flags=re.M)
  s=re.sub(r'^(?:- )?Bachelor of Engineering .*$',lambda m:'- '+degree,s,flags=re.M)
 assert location in s[:500] and degree in s
 put(p,s)
 h=p.with_suffix('.html')
 src=read(h if h.exists() else next(C.glob('16-*-AR.html' if ar else '15-AI*.html')))
 css=src.split('<style>')[1].split('</style>')[0]
 body=markdown.markdown(s)
 nav=f'<nav class="nav"><a href="../index.html#cv-hub">CV Hub</a> · <a download href="./{p.stem}.pdf">PDF</a> · <a href="./{p.name}">Markdown</a></nav>'
 if ar:body=body.replace('<p>Alexandria','<p dir="ltr">Alexandria').replace('<p>AWS Certified','<p dir="ltr">AWS Certified').replace('<li>Bachelor','<li dir="ltr">Bachelor')
 lang='ar" dir="rtl' if ar else 'en'
 printcss='@media print{nav{display:none!important}body{padding:0;margin:0;max-width:none}h1,h2,h3, h3+p{break-after:avoid}li{break-inside:avoid}p,li{orphans:2;widows:2}}'
 if key in ['09','15']:printcss+='@media print{body{line-height:1.32}h2{margin-top:10px}p{margin:4px 0 7px}}'
 if key=='19':printcss+='@media print{body{font:11pt/1.32 Arial}h2{margin-top:12px}h2:nth-of-type(4){break-before:page;margin-top:0}p,ul{margin:.35em 0}}'
 put(h,f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Mostafa A. ElNagar | {html.escape(title)}</title><style>{css}</style><style>{printcss}</style></head><body>{nav}\n{body}</body></html>\n')
 entry=dict(id=key,job_title=title,target_role=title+' | '+spec,cv_file_path='cvs/'+h.name,pdf_download_path='cvs/'+p.stem+'.pdf',source='cvs/'+p.name,specialization=spec,related_skills=skills.split(','),last_updated=str(datetime.date.today()),ats_keywords=[title,spec]+skills.split(','),language='ar' if ar else 'en',kind='reference' if key=='01' else 'cv')
 out.append(entry)
put(root/'cv-registry.json',json.dumps(out,ensure_ascii=False,indent=2)+'\n')
cards=''
for e in out:
 cards+=f"""<div class="card"><span class="card-tag">{e['language'].upper()} · {e['id']}</span><h3>{html.escape(e['job_title'])}</h3><p>{e['specialization']}</p><div class="card-actions"><a class="btn btn-primary" href="./{e['cv_file_path']}">View CV</a><a class="btn btn-secondary" download href="./{e['pdf_download_path']}">Download PDF</a></div></div>\n"""
hub='<section id="cv-hub"><h2 class="section-title">CV Hub · Alexandria and Cairo, Egypt</h2><a class="btn btn-secondary" href="./cv-registry.json">CV Registry</a><div class="grid">'+cards+'</div></section>'
idx=root/'index.html'
s=re.sub(r'<section id="cv-hub">.*?</section>','',read(idx),flags=re.S)
put(idx,s.replace('<main>','<main>'+hub,1))
tracker=root/'17-JOB-TRACKER.html'
s=read(tracker)
lookup={e['id']:e for e in out[1:]}
s=re.sub(r',cv=\{.*?\}, countries=',',cv='+json.dumps({k:'./'+v['cv_file_path'] for k,v in lookup.items()})+', countries=',s)
s=re.sub(r'names=\[.*?\],link=', lambda m:'names='+json.dumps([lookup[k]['job_title'] for k in sorted(lookup)])+',link=',s)
s=s.replace("['15','16'].includes(id)?","cv[id]?")
put(tracker,s)
if '--pdf' in sys.argv:
 for e in out:
  if '--ids' in sys.argv and e['id'] not in sys.argv[sys.argv.index('--ids')+1:]:continue
  pdf=root/e['pdf_download_path']
  with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
   temp=Path(d)/'out.pdf'
   r=subprocess.run([r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless','--disable-background-networking','--user-data-dir='+d,'--no-pdf-header-footer','--print-to-pdf='+str(temp),(root/e['cv_file_path']).as_uri()],capture_output=True,timeout=35)
   if not temp.exists():raise RuntimeError(r.stderr[-400:])
   pdf.write_bytes(temp.read_bytes())
   print(pdf.name,flush=True)
 subprocess.run([sys.executable,'validate.py'],cwd=root,check=True)
