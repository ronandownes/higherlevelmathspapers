"""Make the linked A4 practice and worked editions. Run catalogue.py first."""
import argparse
from collections import defaultdict
from pathlib import Path
import fitz
from catalogue import ROOT, OUT, read

WIDTH, HEIGHT = 595.276,841.89
INK = (.085,.135,.183)
BLUE = (.065,.265,.59)
MUTED = (.30,.36,.41)
GREEN = (.00,.385,.235)
LINE = (.81,.845,.87)
FONTS = {f:fitz.Font(fontname=f) for f in ('helv','hebo','tiro')}

def txt(pg,x,y,s,size=10,font='helv',colour=INK,align='left',limit=520):
    s=str(s).replace('−','-').replace('’',"'").replace('–','-').replace('π','pi').replace('²','^2').replace('√','sqrt').replace('‑','-')
    length = FONTS[font].text_length(s,fontsize=size)
    if length>limit:
        size*=limit/length
        length=limit
    assert size>=7,(size,s)
    if align=='right': x-=length
    pg.insert_text((x,y),s,fontname=font,fontsize=size,color=colour)

def wrap(s,width,sz=10):
    rows=['']
    for w in s.split():
        trial=(rows[-1]+' '+w).strip()
        if FONTS['helv'].text_length(trial,fontsize=sz)>width: rows.append(w)
        else: rows[-1]=trial
    return rows

def logo(pg,x,y):
    for i,j in [(0,0),(26,0)]:pg.draw_line((x+i,y),(x+i,y+20),color=(.52,)*3,width=1.35)
    for i in [0,26]:pg.draw_line((x+i,y),(x+26-i,y+20),color=(.52,)*3,width=1.35)
    for i,j,col in [(0,0,(.9,.2,.16)),(26,0,(.25,.68,.29)),(0,20,(.18,.49,.82)),(26,20,(.1,)*3),(13,10,(.52,)*3)]:
        pg.draw_circle((x+i,y+j),3.9,color=None,fill=col)

def rule(pg,y,x=38,x1=557):
    pg.draw_line((x,y),(x1,y),color=LINE,width=.55)

def organise(catalogue,stem):
    sections = {k:v for k,v in catalogue['sections'].items() if k.startswith(stem+'.')}
    sets = {k:[q for q in catalogue['questions'] if k in q['tags']] for k in sections}
    # Each mixed problem is printed once. Place it in its most specific (smallest) group.
    groups = defaultdict(list)
    for q in catalogue['questions']:
        codes = [k for k in sections if k in q['tags']]
        if codes: groups[min(codes,key=lambda k:len(sets[k]))].append(q)
    order = [q for k in sets for q in groups[k]]
    assert len(order)==len({q['id'] for q in order})
    return sections,sets,order

def make(prefix,title,name,solved):
    sections,sets,order=organise(read(),prefix)
    edition='Worked solutions' if solved else 'Questions'
    source=ROOT/('worked' if solved else '.source')
    book=fitz.open()
    links=[]
    toc=[[1,'Contents',1]]
    def add():return book.new_page(width=WIDTH,height=HEIGHT)
    def jump(pg,x,y,w,h,to):
        links.append((pg.number,fitz.Rect(x,y,x+w,y+h),to))
    cover=add()
    # Split the lists at row boundaries, keeping each section heading with its entries.
    index={}
    pages=[]
    for code,rows in sets.items():
        parts=[]
        pack=[]
        y=146
        for row in rows:
            text=wrap(row['tags'][code],367,10)
            height=16+len(text)*13
            if y+height>775:
                parts.append(pack)
                pack=[]
                y=146
            pack.append((row,text,height))
            y+=height
        if pack: parts.append(pack)
        index[code]=len(pages)+1
        for j,part in enumerate(parts):
            pages.append((code,part,j+1,len(parts)))
    first={}
    start=len(pages)+1
    for q in order:
        first[q['id']]=start
        start+=q['last']-q['first']+1
    logo(cover,42,41)
    txt(cover,81,56,'Well Connected',13,'hebo')
    txt(cover,555,55,'LEAVING CERTIFICATE    /    HIGHER LEVEL',9,'hebo',MUTED,'right')
    rule(cover,82)
    txt(cover,38,144,title,37,'tiro')
    txt(cover,39,180,edition+'    /    2014 - 2026',15,'hebo',BLUE)
    txt(cover,39,216,f'{len(order)} complete questions    ·    Papers 1 and 2',11)
    txt(cover,39,255,'Choose a section, then select a question to open the exam page.',11)
    txt(cover,39,273,'A question in several sections appears only once in the booklet.',11)
    txt(cover,39,327,'SYLLABUS SECTION',9,'hebo',MUTED)
    txt(cover,553,327,'PAGE',9,'hebo',MUTED,'right')
    y=340
    for code,section in sections.items():
        rule(cover,y)
        txt(cover,39,y+27,code,12,'hebo',GREEN)
        txt(cover,81,y+27,section['title'],12,'helv',INK,limit=431)
        txt(cover,552,y+27,index[code]+1,12,'hebo',BLUE,'right')
        jump(cover,36,y,524,44,index[code])
        y+=44
    rule(cover,y)
    if solved:
        txt(cover,38,709,'Blue working',11,'hebo',BLUE)
        txt(cover,146,709,'Follow each step in the original answer space.',11)
        txt(cover,38,736,'Green marks',11,'hebo',GREEN)
        txt(cover,146,736,'Read each scale once, including when several parts share it.',11)
    else:
        txt(cover,38,718,'Name',11,'hebo')
        rule(cover,721,82,342)
        txt(cover,368,718,'Date',11,'hebo')
        rule(cover,721,407,555)
    rule(cover,775)
    txt(cover,38,798,'Examination material © State Examinations Commission',9,'helv',MUTED)
    txt(cover,555,798,'Mathematics    /    Higher Level',9,'hebo',MUTED,'right')
    for num,(code,part,seq,n) in enumerate(pages):
        pg=add()
        if seq==1:toc.append([1,code+' '+sections[code]['title'],pg.number+1])
        txt(pg,38,37,'Contents',10,'hebo',BLUE)
        jump(pg,30,17,75,27,0)
        txt(pg,557,37,title+'    /    '+edition,10,'hebo',MUTED,'right')
        rule(pg,52)
        txt(pg,38,84,code+'    '+sections[code]['title'],20,'tiro',INK,limit=516)
        for i,line in enumerate(wrap(sections[code]['skills'],510,10)):
            txt(pg,38,107+i*13,line,10,'helv',MUTED)
        y=146
        for q,lines,h in part:
            rule(pg,y)
            txt(pg,38,y+18,f"{q['year']}   P{q['paper']}   Q{q['number']}",10,'hebo',BLUE)
            for i,line in enumerate(lines):txt(pg,139,y+18+13*i,line)
            dest=first[q['id']]
            txt(pg,555,y+18,dest+1,10,'hebo',BLUE,'right')
            jump(pg,35,y,525,h,dest)
            y+=h
        rule(pg,y)
        rule(pg,786)
        if num:
            txt(pg,38,807,'Previous index',9,'hebo',BLUE)
            jump(pg,32,788,90,29,pg.number-1)
        if num+1<len(pages):
            txt(pg,246,807,'Next index',9,'hebo',BLUE)
            jump(pg,228,788,100,29,pg.number+1)
        txt(pg,557,807,'Page '+str(pg.number+1),9,'helv',MUTED,'right')
    docs={}
    toc.append([1,edition,len(book)+1])
    for q in order:
        key=f"{q['year']}-P{q['paper']}"
        if key not in docs: docs[key]=fitz.open(source/(key+'.pdf'))
        doc=docs[key]
        assert first[q['id']]==len(book)
        info=f"{q['year']}    /    Paper {q['paper']}    /    Q{q['number']}"
        toc.append([2,info+'    '+q['skill'],len(book)+1])
        for page in range(q['first'],q['last']+1):
            pg=add()
            clip=doc[page-1].rect
            if key=='2017-P2' and page==12:
                if q['number']==7:clip.y1=503
                else:clip.y0=503
            rect=fitz.Rect(7,33,WIDTH-7,HEIGHT-6)
            factor=min(rect.width/clip.width,rect.height/clip.height)
            target=fitz.Rect((WIDTH-clip.width*factor)/2,33,(WIDTH+clip.width*factor)/2,33+clip.height*factor)
            pg.show_pdf_page(target,doc,page-1,clip=clip)
            txt(pg,28,21,'Contents',9,'hebo',BLUE)
            jump(pg,19,4,64,26,0)
            x=96
            for code in sections:
                if code in q['tags']:
                    txt(pg,x,21,code,9,'hebo',GREEN)
                    jump(pg,x-7,4,29,26,index[code])
                    x+=30
            txt(pg,443,21,info,9,'hebo',INK,'right')
            txt(pg,565,21,'Page '+str(pg.number+1),9,'helv',MUTED,'right')
            rule(pg,30,27,568)
    for i,box,target in links:
        book[i].insert_link(dict(kind=fitz.LINK_GOTO,page=target,to=fitz.Point(0,0)) | {'from':box})
    book.set_toc(toc)
    book.set_metadata({'title':f'{title} | {edition} | Higher Level Mathematics 2014–2026',
                       'author':'Well Connected · Ronan Downes','subject':'Examination papers and schemes © State Examinations Commission'})
    path=OUT/'booklets'/(name+('-worked' if solved else '-questions')+'.pdf')
    path.parent.mkdir(exist_ok=True,parents=True)
    book.save(path,garbage=4,deflate=True,use_objstms=1)
    for doc in docs.values():doc.close()
    with fitz.open(path) as check:
        assert len(check)==start
        assert [l['page'] for page in check for l in page.get_links()]==[target for i,box,target in links]
        print(path.name,len(order),'questions,',start,'pages,',len(links),'links,',path.stat().st_size,'bytes',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--edition',choices=['questions','worked','both'],default='both')
    args=parser.parse_args()
    for prefix,title,name in [('1','Statistics and Probability','statistics'),('4','Algebra','algebra')]:
        for solved in (False,True):
            if args.edition=='both' or args.edition==('worked' if solved else 'questions'):
                make(prefix,title,name,solved)
