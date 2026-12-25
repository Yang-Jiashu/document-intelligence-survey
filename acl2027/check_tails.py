#!/usr/bin/env python3
"""Check the final rendered lines of an ACL review-mode PDF.

python3 check_tails.py main.pdf [--all] [--threshold 60] [--display]
Requires PyMuPDF. Reports the actual glyph bounding width relative to the
column or caption width. Headings, equation lines, noncaption float content
and bibliographies are excluded. --display adds text just before a display,
for optional visual inspection only. If the TeX is present, paragraph counts
and source positions are cross-checked against the rendered PDF.
"""
import argparse,re,unicodedata
from pathlib import Path
import fitz
from statistics import mean
from dataclasses import dataclass
from difflib import SequenceMatcher

cm=72/2.54
L=2.5*cm
W=16*cm
C=(W-.6*cm)/2
R=L+C+.6*cm
A=C-1.2*cm

@dataclass
class Line:
    p:int
    num:int
    text:str
    width:float
    maxw:float
    kind:str
    start:bool
    role:str=''
    def frac(self):return 100*self.width/self.maxw

def pos(s):return s['origin'][0]
def yy(s):return s['origin'][1]
def bold(s):return ('Medi' in s['font'] or 'Bold' in s['font'])
def combine(sp):
    ans=''
    end=0
    for s in sorted(sp,key=pos):
        if pos(s)>end+1 and ans:ans+=' '
        ans+=s['text']
        end=s['bbox'][2]
    return ' '.join(ans.split())
def width(sp):
    return max(s['bbox'][2] for s in sp)-min(s['bbox'][0] for s in sp)
def isnum(s):
    return (pos(s)<40 or pos(s)>550 or (s['color']==12566463 and bold(s) and 7.7<s['size']<8.2)) and re.fullmatch(r'\d{3,}',s['text'].strip())
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s).lower() if 'a'<=c<='z' or c.isnumeric())
def sources(main):
    # This supplements PDF checks with source positions. The PDF remains authoritative.
    blocks=[]
    captions={}
    counters={'Figure':0,'Table':0}
    lines=[]
    def expand(file):
        if not file.exists():return
        for n,t in enumerate(file.read_text().splitlines(),1):
            t=re.sub(r'(?<!\\)%.*','',t).strip()
            m=re.match(r'^\\input\{([^}]+)\}$',t)
            if m and 'taxonomy' not in t:expand(file.parent/Path(m[1]).with_suffix('.tex'))
            else:lines.append((file.stem,n,t))
    expand(main)
    if not lines:return [],{}
    active=False;floatname=None;group=[];math=False
    def done():
        if not group:return
        f,n,_=group[0]
        t=' '.join(q[2] for q in group)
        t=re.sub(r'\\(?:cite\w*|ref|label|pageref)(?:\[[^\]]+\])*\{[^}]+\}', '',t)
        t=re.sub(r'\\[A-Za-z@]+','',t)
        if len(norm(t))>1:blocks.append((f,n,norm(t)))
        group.clear()
    for f,n,t in lines:
        if t.startswith(r'\begin{document}'):active=True;continue
        if not active:continue
        if floatname:
            if t.startswith(r'\caption'):
                kind,star=floatname
                counters[kind]+=1
                captions[kind+' '+str(counters[kind])]=(f,n,star)
            if re.match(r'\\end\{(table|figure)\*?\}',t):floatname=None
            continue
        m=re.match(r'\\begin\{(table|figure)(\*?)\}',t)
        if m:done();floatname=(m[1].title(),m[2]);continue
        if t.startswith(r'\['):math=True
        if math:
            if r'\]' in t:math=False
            continue
        if not t or re.match(r'\\(?:begin|end|(?:sub)*section|appendix|maketitle|clearpage|newpage|bibliography|par\b)',t):
            done();continue
        if re.match(r'\\(?:label|setlength|renewcommand|vspace|pagebreak|noindent\s*$|smallskip|medskip|bigskip|raggedbottom|centering|parfillskip|newcommand|input|hyphenation|setcounter)',t):continue
        if t.startswith(r'\paragraph'):done()
        group.append((f,n,t))
    done()
    return blocks,captions

def extract(pdf,capmap):
    rows=[];caps=[]
    mode='main'
    stale=0
    for p in pdf:
        # Numbered lines in the outer margins give an unambiguous reading order,
        # even when there are multiline figures above or between text blocks.
        sp=[s for b in p.get_text('dict')['blocks'] for li in b.get('lines',[]) for s in li['spans'] if s['text'].strip()]
        marks=sorted([s for s in sp if isnum(s)],key=lambda s:int(s['text']))
        content=[s for s in sp if 55<pos(s)<540 and not isnum(s)]
        stale+=sum(55<pos(s)<540 for s in marks)
        for mark in marks:
            y=yy(mark);right=(pos(mark)>540 or 220<pos(mark)<270);left=R if right else L
            grp=[s for s in content if (pos(s)>298)==right and abs(yy(s)-y)<4.3]
            grp.sort(key=pos)
            if not grp:continue
            t=combine(grp);num=int(mark['text'])
            if t=='References' and bold(grp[0]):mode='references'
            if mode=='references' and re.match(r'^A\s+',t) and bold(grp[0]) and grp[0]['size']>11.4:mode='appendix'
            if mode=='references':continue
            if t=='Abstract' and bold(grp[0]):mode='abstract'
            if mode=='abstract' and re.match(r'^1\s+',t) and bold(grp[0]):mode='main'
            h=all(bold(s)for s in grp)
            iseq=all(s['font'].startswith(('CM','MS','Symbol'))for s in grp)
            indent=pos(grp[0])-left-(.6*cm if mode=='abstract' else 0)
            kind='head' if h else 'eq' if iseq else 'body'
            start=bold(grp[0]) or 7<indent<14 or t.startswith("•")
            role=mode
            rows.append(Line(p.number+1,num,t,width(grp),A if mode=='abstract' else C,kind,start,role))
        for s in content:
            m=re.match(r'^(Figure|Table)\s+(\d+)\s*:',s['text'])
            if not m or not 9.55<s['size']<10.44:continue
            label=m[1]+' '+m[2]
            wide=bool(capmap.get(label,(None,None,s['bbox'][2]-pos(s)>C+8))[2])
            right=pos(s)>298;left=R if right else L
            w=W if wide else C
            y=yy(s);k=0
            while True:
                grp=[g for g in content if left-3<pos(g)<left+w+2 and abs(yy(g)-y)<4.3 and g['size']<10.52]
                if not grp:break
                if k and min(pos(g) for g in grp)-left>4:break
                tail=Line(p.number+1,0,combine(grp),width(grp),w,'caption',False,label)
                y+=12*72/72.27;k+=1
            if k:caps.append(tail)
    if stale:print(f'WARNING: {stale} margin line numbers overlap the page body. Recompile until lineno stabilizes.')
    return rows,caps

def group_rows(rows,displays):
    groups=[]
    active=[]
    for row in rows:
        if (row.kind=='head' or row.start or (active and row.num!=active[-1].num+1)):
            if active:groups.append(active)
            active=[]
        if row.kind=='head':continue
        if row.kind=='eq' and active:displays.append(active[-1])
        active.append(row)
    if active:groups.append(active)
    return groups

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pdf',type=Path,nargs='?',default=Path(__file__).resolve().with_name('main.pdf'))
    ap.add_argument('--threshold',type=float,default=50.)
    ap.add_argument('--all',action='store_true')
    ap.add_argument('--display',action='store_true')
    args=ap.parse_args()
    src,capmap=sources(args.pdf.with_suffix('.tex'))
    pdf=fitz.open(args.pdf)
    rows,caps=extract(pdf,capmap)
    before=[]
    groups=group_rows(rows,before)
    if src:print(f'PDF: {len(groups)} paragraphs, {len(caps)} captions. Source: {len(src)} paragraphs, {len(capmap)} captions.')
    if not groups:raise SystemExit('No numbered body lines found. Compile the ACL review version with margin line numbers.')
    issues=[]
    stats=[]
    def report(line,position,role,special=False):
        f=line.frac()
        fail=f<=args.threshold
        var='*'if fail else ' '
        if args.all or fail or special: print(f'{var} {f:5.1f}% p{line.p:02d} L{line.num:04d} {position:<14s} {role:<10s} | {line.text}')
        if not special:stats.append((role,line))
    for k,group in enumerate(groups):
        if group[-1].kind=='eq':continue
        source='-'
        if src:
            t=norm(''.join(q.text for q in group))
            score=lambda z:SequenceMatcher(None,z[2],t,autojunk=False).ratio()
            nearby=src[max(0,k-4):k+5] or src
            guess=src[k] if k<len(src) else nearby[0]
            sim=score(guess)
            if sim<.60:
                guess=max(nearby,key=score)
                sim=score(guess)
            if sim<.60:
                guess=max(src,key=score)
                sim=score(guess)
            source=guess[0]+':'+str(guess[1])
            if sim<.55:issues.append((group[0].num,source,round(sim,2),group[0].text))
        report(group[-1],source,group[-1].role)
    for cap in caps:
        f,n,_=capmap.get(cap.role,('?',0,False))
        report(cap,f+':'+str(n),cap.role)
    if args.display:
        for line in before:report(line,'(optional)','pre-display',True)
    for label in ['abstract','main','appendix','captions','overall']:
        items=[line for role,line in stats if role==label or (label=='captions' and line.kind=='caption') or label=='overall']
        if items:
            lo=min(items,key=Line.frac)
            failed=sum(x.frac()<=args.threshold for x in items)
            print(f'{label:10s} {len(items):2d} tails. Minimum {lo.frac():.1f}% on p{lo.p} '+(lo.role if lo.kind=='caption' else 'L'+str(lo.num))+f'. Mean {mean(x.frac() for x in items):.1f}%. At/below {args.threshold:g}%: {failed}.')
    if issues:print('Uncertain matches (verify source):',issues)
    if any(line.frac() <= args.threshold for _, line in stats):
        raise SystemExit(1)
if __name__=='__main__':main()
