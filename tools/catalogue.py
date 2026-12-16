"""Generate the search index and booklet metadata from SECTIONS.md and the exam index."""
import json
import re
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'publish'
def read():
    src = json.loads((ROOT/'data/questions.json').read_text(encoding='utf-8'))
    tags = defaultdict(dict)
    sections = {}
    lines = (ROOT/'SECTIONS.md').read_text(encoding='utf-8').splitlines()
    for i, line in enumerate(lines):
        heading = re.fullmatch(r'## (\d+\.\d+) (.+)',line)
        if heading:
            code, name = heading.groups()
            assert code not in sections and lines[i+2]
            sections[code] = dict(title=name, skills=lines[i+2])
        elif line.startswith('|') and not line.startswith(('| Year','| ---')):
            year,paper,number,part = [x.strip() for x in line.strip('|').split('|')]
            key = f'{year}-{paper}-{number}'
            assert part and code not in tags[key], (key,code)
            tags[key][code] = part
    assert all(f'1.{n}' in sections for n in range(1,8))
    rows = {}
    for pair, items in src.items():
        y,p = pair.split('-')
        for q in items:
            key = pair+'-'+str(q['number'])
            stop = q['exam_end']
            # 2017 P2 Q7 and Q8 share page 12.
            last = stop[0] - (stop[1]<200)
            row = dict(id=key,year=y,paper=p,number=q['number'],strand=q['strand'],
                skill=q['skill'],first=q['exam'][0],last=last,
                scheme=q['model'][0],marks=q.get('marks',q['model'])[0],
                tags=tags.pop(key,{}))
            # Only advance the viewer where the subsection starts on a later page.
            part_pages = {}
            for code,description in row['tags'].items():
                match = re.match(r'^\(([a-z])(?:\)|,|–)',description)
                if not match or match[1]=='a' or last==row['first']:continue
                import fitz
                with fitz.open(ROOT/'.source'/f'{y}-P{p}.pdf') as doc:
                    found = [i for i in range(row['first'],last+1)
                             if any(w[0]<90 and w[4]=='('+match[1]+')' for w in doc[i-1].get_text('words'))]
                    if len(found)==1 and found[0]>row['first']:part_pages[code]=found[0]
            if part_pages:row['partPages']=part_pages
            assert row['first'] <= last and key not in rows
            if row['strand'] in ('Statistics and probability','Algebra'):
                assert row['tags'],key
            rows[key] = row
    assert not tags, tags
    return dict(sections=sections, questions=sorted(rows.values(),key=lambda r:(-int(r['year']),r['paper'],r['number'])))
if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    (OUT/'catalogue.json').write_text(json.dumps(read(),ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
