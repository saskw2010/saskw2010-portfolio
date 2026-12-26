from pathlib import Path
import re,json,unicodedata,zipfile
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import fitz
def norm(s):return ' '.join(unicodedata.normalize('NFKC',s).replace('\u200e','').replace('\u200f','').split())
def guard(s,p):
 if re.search(r"\bmca\b|mansour[ah]|ماج[س]تير|المن[ص]ورة|master(?:['’]s|s)?\s+(?:degree|of\s+computer|in\s+software)|2002\s*[-–—]\s*2004",norm(s),re.I):raise ValueError(str(p))
class Links(HTMLParser):
 def handle_starttag(self,t,a):
  u=dict(a).get('href','')
  if u and not urlsplit(u).scheme and not u.startswith(('#','//')):
   target=self.file.parent/unquote(urlsplit(u).path)
   assert target.is_file(),(self.file,target)
if __name__=='__main__':
 data=json.loads(Path('cv-registry.json').read_text(encoding='utf8'))
 assert len(set(e['id'] for e in data))==len(data)
 master=Path(data[0]['source']).read_text(encoding='utf8')
 degree=master.split('## Education\n')[1].strip().splitlines()[0][2:]
 assert degree=='Bachelor of Engineering – Electrical Engineering, Computer Engineering and Automatic Control, Tanta University, Egypt, 2000.'
 assert set(Path('cvs').glob('*.md'))-{p for p in Path('cvs').glob('*.md') if p.name[:2] in ['06','13','14']}=={Path(e['source']) for e in data}
 for p in Path('.').rglob('*'):
  if not p.is_file() or '.git' in p.parts:continue
  if p.suffix=='.pdf':
   with fitz.open(p) as d:
    s=' '.join(x.get_text() for x in d)
    assert all(x.get_text().strip() for x in d)
  elif p.suffix=='.docx':
   with zipfile.ZipFile(p) as z:s=' '.join(re.sub('<[^>]+>','',z.read(i).decode()) for i in z.namelist() if i.endswith('.xml'))
  elif p.suffix in ['.md','.html','.json','.txt','.jinja','.py','.js','.yaml','.yml']:s=p.read_text(encoding='utf-8-sig')
  else:continue
  if p.suffix=='.html':
   l=Links();l.file=p;l.feed(s)
  guard(s,p)
  if any(str(p.as_posix()) in (e['source'],e['cv_file_path'],e['pdf_download_path']) for e in data):
   assert degree in norm(s) and 'Alexandria and Cairo, Egypt' in norm(s),(p,norm(s)[:230])
 for e in data:
  for k in ['source','cv_file_path','pdf_download_path']:
   assert Path(e[k]).is_file()
   if k!='source':assert './'+e[k] in Path('index.html').read_text(encoding='utf8')
 print('Validated',len(data),'records, extracted PDF text, HTML links and source data')
