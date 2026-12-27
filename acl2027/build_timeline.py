"""Rebuild Figure 1 and the Appendix D source index from timeline.csv.

Run in acl2027 with Python, PyMuPDF, ReportLab and Ghostscript. The ribbon
and selected marks come from Beyond OCR. See logos/README.md for sources.
"""
from pathlib import Path
from datetime import date
from io import BytesIO
from reportlab.lib.utils import ImageReader
import calendar
import csv
import re
import subprocess
import sys
import tempfile
import fitz
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth

HERE = Path(__file__).parent.resolve()
source = Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent / 'docs/paper.pdf'
with (HERE / 'timeline.csv').open() as f:
    rows = list(csv.DictReader(f))
assert len(rows) == len(set(r['name'] for r in rows)) == 30
assert [r['submitted'] for r in rows] == sorted(r['submitted'] for r in rows)
keys = set(re.findall(r"^@\w+\{([^,]+),", (HERE/'refs.bib').read_text(), re.M))
assert all(r['bibkey'] in keys for r in rows)
assert len({r['bibkey'] for r in rows}) == 28
W,H = 1100,646
ink,muted,sepia = '#142735','#243540','#503310'
colors=[('Representation','#935815','#FEF1CE'),('Acquisition','#116953','#DFF5E5'),
        ('Reasoning','#6A4299','#EAE2FE'),('Verification','#2E528F','#D6DCF3')]
bold,roman='Times-Bold','Times-Roman'

def ribbon():
    with fitz.open(source) as d:
        obj=next(x for x in d[2].get_xobjects() if tuple(x[3])==(0,0,W,H))
        s=d.xref_stream(obj[0]).decode('latin1')
    start=s.index('.933333 .917647 .886275 rg')
    end=s.index('BT /F2 14 Tf',start)
    turns=s.index('.52549 .411765 .266667 RG',end)
    paths=s[start:end]+s[turns:s.index('.262745 .486275 .603922 rg',turns)]
    assert not any(t in paths for t in ['BT',' Do','Tj'])
    return paths

def text(x,y,label,size,font=roman,color=ink,align='left'):
    c.setFillColor(HexColor(color))
    c.setFont(font,size)
    {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,y,label)

def stroke(x1,y1,x2,y2,color,width=1):
    c.setLineWidth(width)
    c.setStrokeColor(HexColor(color))
    c.line(x1,y1,x2,y2)

def glyph(x,y,op,scale=1):
    """The same four silhouettes are distinguishable without color."""
    c.saveState()
    c.translate(x,y)
    c.scale(scale,scale)
    col=HexColor(colors[op-1][1])
    c.setFillColor(col)
    c.setStrokeColor(col)
    c.setLineWidth(2.1)
    c.setLineCap(1)
    c.setLineJoin(1)
    if op==1:
        for i,j,w,h in [(-8,3,16,5),(-8,-8,6,9),(0,-8,8,9)]:
            c.roundRect(i,j,w,h,1.1,fill=1,stroke=0)
    elif op==2:
        c.setLineWidth(2.9)
        c.circle(-2,2,6)
        c.line(2.5,-2.5,8,-8)
    elif op==3:
        for a,b in [((-6,6),(6,0)),((-6,-6),(6,0))]:
            c.line(*a,*b)
        for a,b in [(-6,6),(-6,-6),(6,0)]:
            c.circle(a,b,3.35,fill=1,stroke=0)
    else:
        c.circle(0,0,9,stroke=0,fill=1)
        c.setStrokeColor(HexColor('#FFFFFF'))
        c.line(-4,0,-1,-3.3)
        c.line(-1,-3.3,4.6,3.5)
    c.restoreState()

def load_marks():
    """Match logos to neighboring labels on the two Beyond OCR scrolls."""
    marks = {}
    anchors = {2: {'owl':'DocOwl', 'monkey':'TextMonkey', 'miner':'MinerU2.5',
                   'deepseek':'DeepSeek-OCR', 'qwen':'Qwen-VL'},
               3: {'colpali':'ColPali', 'visrag':'VisRAG', 'tablegpt':'TableGPT2',
                   'vidorag':'ViDoRAG', 'pilot':'DocPilot', 'google':'TAPAS',
                   'microsoft':'TAPEX'}}
    with fitz.open(source) as doc:
        for i, labels in anchors.items():
            page = doc[i]
            images = page.get_image_info(xrefs=True)
            masks = {item[0]:item[1] for item in page.get_images()}
            for key, name in labels.items():
                word = next(w for w in page.get_text('words') if w[4].rstrip('†') == name)
                x, y = word[0]-3.79, word[1]+4.30
                matches = [im for im in images if abs(im['bbox'][2]-x)<1 and abs(im['bbox'][1]-y)<1]
                assert len(matches)==1, (name, matches)
                ref = matches[0]['xref']
                image = fitz.Pixmap(doc, ref)
                if masks[ref]:
                    image = fitz.Pixmap(image, fitz.Pixmap(doc, masks[ref]))
                marks[key] = ImageReader(BytesIO(image.tobytes("png")))
    for path in sorted((HERE/'logos').glob('*.png')):
        marks[path.stem] = ImageReader(str(path))
    assert set(marks) == {row['mark'] for row in rows}
    return marks

def entry(x,y,r):
    op=int(r['operation'])
    color,bg=colors[op-1][1:]
    # Place the mark beside the name and the operation beside the description.
    key = r['mark']
    mark = marks[key]
    size = {'chase':19, 'microsoft':19, 'aws':24, 'dab':26,
            'google':24, 'qwen':23, 'alibaba':24, 'ustc':22}.get(key,22)
    width, height = mark.getSize()
    scale = size / max(width, height)
    width, height = width*scale, height*scale
    c.drawImage(mark,x+8-width/2,y+7.5-height/2,width,height,mask='auto')
    glyph(x+8,y-14.5,op,0.54)
    x+=26
    name=r['name']
    size=22.8
    w=stringWidth(name,bold,size)
    assert w<166,(name,w)
    c.setFillColor(HexColor(bg))
    c.roundRect(x-3,y-3.4,w+6,21.2,2,fill=1,stroke=0)
    text(x,y,name,size,bold)
    sub=r['focus']
    assert stringWidth(sub,roman,18.4)<167,sub
    text(x,y-20,sub,18.4,roman,muted)
    links.append((x-30,y-4,w+33,23,'https://arxiv.org/abs/'+r['arxiv']))

def draw():
    c.saveState()
    c.translate(0, 2.8)
    c.scale(1, .965)
    c.addLiteral(ribbon())
    c.restoreState()
    text(63,617,'Large language models and systems for document QA',27,bold)
    text(1037,617,'2023–2026',23,bold,sepia,'right')
    text(63,594,'Dates mark first paper submissions. Logos identify projects, families or organizations.',17.5,roman,muted)
    text(925,594,'Read in order',17.5,roman,muted,'right')
    for x,k in [(950,1),(984,-1),(1018,1)]:
        stroke(x-10*k,599,x+10*k,599,muted,1.4)
        for dy in (-4,4):
            stroke(x+3*k,599+dy,x+10*k,599,muted,1.4)
    # One pair per station, top entry first. Month ranges use arXiv v1 dates.
    for i in range(15):
        r,j=divmod(i,5)
        if r==1: j=4-j
        center=157+j*195
        cy=[[472,478,471,463.5,466],[275,281.6,275.8,268.4,268.6],
            [80,84,79,74.9,78]][r][j]
        cy=cy*.965+2.8
        a,b=rows[2*i:2*i+2]
        t,u=map(lambda row:date.fromisoformat(row['submitted']),(a,b))
        assert t.year==u.year
        lab=calendar.month_abbr[t.month]
        if t.month!=u.month: lab+='–'+calendar.month_abbr[u.month]
        lab+=' '+str(u.year)
        text(center,cy-6.0,lab,18.3,bold,sepia,'center')
        if j<4:
            mid=center+97.5
            v=cy+([[4,-3,-5,1.0],[4,-2,-4,-1],[2,-1,-3,1]][r][j])
            k=-1 if r==1 else 1
            for dy in (-3.8,3.8):
                stroke(mid-2.8*k,v+dy,mid+2*k,v,'#A88752',1.45)
        offset=[98,108,109][r]
        x=center-89
        entry(x,cy+offset,a)
        entry(x,cy+offset-49,b)
        stroke(center,cy+16,center,cy+offset-76,'#B6A280',1.1)
    for i,x in enumerate([77,350,595,837]):
        label,col,_=colors[i]
        glyph(x,24,i+1,1.06)
        text(x+17,18,'§3.'+str(i+1)+'  '+label,19.5,bold,col)

def write_tex():
    lines=[r'% Generated by build_timeline.py. Restore clickable paper names in pdfLaTeX.',
           r'\begingroup%',r'\setlength{\unitlength}{1bp}%',
           r'\begin{picture}(1100,646)',r'\put(0,0){\includegraphics[width=1100bp]{reading.pdf}}%',
           r'\newcommand{\scrolltarget}[5]{\put(#1,#2){\href{#5}{\phantom{\rule{#3bp}{#4bp}}}}}%']
    # Offset the default one-point link margin at the ACL text width.
    for x,y,w,h,url in links:
        lines.append(r'\scrolltarget'+''.join('{%.3f}'%k for k in [x+2.42,y+2.42,w-4.84,h-4.84])+'{'+url+'}%')
    (HERE/'reading.tex').write_text('\n'.join(lines+[r'\end{picture}%',r'\endgroup','']))
    def ref(r):
        return r'%s & \href{https://arxiv.org/abs/%s}{%s} & \S3.%s & \citep{%s}'%(
            r['name'],r['arxiv'],r['submitted'][2:],r['operation'],r['bibkey'])
    lines=['% Generated from timeline.csv. Read down the left half, then down the right.']
    for i,(a,b) in enumerate(zip(rows[:15],rows[15:])):
        if i in (5,10):lines.append(r'\addlinespace[3pt]')
        lines.append(ref(a)+' & '+ref(b)+r'\\')
    lines.append(r'\bottomrule')
    (HERE/'using.tex').write_text('\n'.join(lines)+'\n')

with tempfile.TemporaryDirectory() as td:
    raw=Path(td)/'raw.pdf'
    embedded=Path(td)/'embedded.pdf'
    links=[]
    marks=load_marks()
    c=Canvas(str(raw),pagesize=(W,H),invariant=True)
    draw()
    c.showPage()
    c.save()
    subprocess.run(['gs','-q','-dSAFER','-dBATCH','-dNOPAUSE','-sDEVICE=pdfwrite',
        '-dCompatibilityLevel=1.5','-dEmbedAllFonts=true','-dSubsetFonts=true',
        '-dAutoRotatePages=/None','-sOutputFile='+str(embedded),'-c',
        '<</NeverEmbed []>> setdistillerparams','-f',str(raw)],check=True)
    with fitz.open(embedded) as d:
        d.set_metadata({'title':'Large language models and systems for document QA, 2023–2026',
                        'subject':'Paper dates are arXiv v1 submissions. The four evaluated models use the dates of the evaluation studies. Scroll adapted from Beyond OCR, Fig. 2.'})
        for x,y,w,h,url in links:
            d[0].insert_link({'kind':fitz.LINK_URI,'uri':url,'from':fitz.Rect(x,H-y-h,x+w,H-y)})
        d.save(HERE/'reading.pdf',garbage=4,deflate=True)
    write_tex()

