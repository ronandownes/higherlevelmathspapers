"""Rebuild the GitHub Pages PDFs, local search index and Markdown guides."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import fitz
from build_papers import CACHE, SOURCES, OUTPUT, build, source, digest
from catalogue import ROOT, OUT, read

SITE = 'https://ronandownes.github.io/past_papers_lc_maths_hl/'
WORKED = ROOT/'worked'


def guides(catalogue):
    rows = catalogue['questions']
    for year in sorted(set(q['year'] for q in rows)):
        md = [f'# {year} · Higher Level Mathematics','',
              f'[Find a question]({SITE}?view=questions&year={year}) · [Syllabus sections](../SECTIONS.md)','']
        for paper in ['1','2']:
            key = year+'-P'+paper
            exam = SITE+'papers/'+key+'.pdf'
            answer = SITE+'worked/'+key+'.pdf'
            scheme = SITE+'papers/'+year+'-scheme.pdf'
            md += ['## Paper '+paper,'',
                f'[Original paper]({exam}) · [Worked paper]({answer}) · [SEC marking scheme]({scheme})','',
                '| Question | Strand | Mathematical skill | Solution |',
                '|---|---|---|---|']
            for q in rows:
                if q['year']!=year or q['paper']!=paper:continue
                n,pg=q['number'],q['first']
                notes=f' · [Teaching notes](../2026/Paper-{paper}-worked-solutions.md#question-{n})' if year=='2026' else ''
                marks=f" · [Marks]({scheme}#page={q['marks']})" if q['marks']!=q['scheme'] else ''
                md.append(f"| [Q{n}]({exam}#page={pg}) | {q['strand']} | {q['skill']} | [Worked]({answer}#page={pg}) · [SEC p. {q['scheme']}]({scheme}#page={q['scheme']}){marks}{notes} |")
            md.append('')
        (ROOT/'guides'/f'{year}.md').write_text('\n'.join(md),encoding='utf-8')


def run(name):
    subprocess.run([sys.executable,str(ROOT/'tools'/name)],check=True,cwd=ROOT)


def assemble():
    rows=read()['questions']
    for folder in ['worked','papers']:(OUT/folder).mkdir(exist_ok=True,parents=True)
    for key,meta in SOURCES.items():
        path=CACHE/(key+'.pdf')
        assert digest(path)==meta['sha256']
        shutil.copyfile(path,OUT/'papers'/path.name)
        if key.endswith('scheme'): continue
        year,paper=key.split('-P')
        group=[q for q in rows if q['year']==year and q['paper']==paper]
        with fitz.open(WORKED/path.name) as solved,fitz.open(path) as original:
            assert len(solved)==len(original)==meta['pages']
            assert [r[2] for r in solved.get_toc()]==[q['first'] for q in group],key
            for q in group:
                assert q['last']<=len(original)
                assert max(q['scheme'],q['marks'])<=SOURCES[year+'-scheme']['pages']
                colours=set()
                for page in range(q['first']-1,q['last']):
                    assert solved[page].rect==original[page].rect
                    for block in solved[page].get_text('dict',flags=0)['blocks']:
                        for line in block.get('lines',[]):
                            for span in line['spans']:
                                red,green,blue=fitz.sRGB_to_rgb(span['color'])
                                if blue>green>red:colours.add('blue')
                                if green>blue>red:colours.add('green')
                assert len(colours)==2,(q['id'],colours)
        shutil.copyfile(WORKED/path.name,OUT/'worked'/path.name)
    print(f"Checked {len(rows)} questions and {len(SOURCES)} source files.")


if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    WORKED.mkdir(exist_ok=True)
    for key in SOURCES: source(key)
    run('render_2026.py')
    for number in [1,2]:
        build(2026,number)
        shutil.copyfile(OUTPUT/'2026'/f'Paper-{number}-Exposition.pdf',WORKED/f'2026-P{number}.pdf')
    run('worked_early.py')
    for year in range(2016,2026):run(f'worked_{year}.py')
    assemble()
    guides(read())
    run('catalogue.py')
    run('booklets.py')
