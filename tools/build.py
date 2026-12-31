import re,html,base64,json,shutil,sys
from pathlib import Path
import nbformat as nbf,markdown
from PIL import Image
from nbclient import NotebookClient
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import HtmlFormatter
from figs import F
from quiz import Q,G
import demos
HERE=Path(__file__).resolve().parent
WORK=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent      # data/ 폴더가 있는 곳
ROOT=Path(sys.argv[2]) if len(sys.argv)>2 else HERE.parent;DOC=ROOT/'docs'
SITE='https://nabilera1.github.io/Kaggle-Knowhow/';REPO='https://github.com/nabilera1/Kaggle-Knowhow'
L=[dict(id='l0',no='준비',dir='0-data',nb='0_data_analysis',t='데이터 분석 첫걸음',d='남극 펭귄 344마리의 기록으로 표를 다루고, 그래프를 그리고, 숫자에 속지 않는 법을 배웁니다. 파이썬이 처음이어도 괜찮아요.',data='penguins',tags='파이썬 기초, pandas, 그래프, 상관관계',src='데이터: Palmer Penguins(Gorman 외, CC0)',prep='- 펭귄 데이터는 코드가 알아서 가져옵니다. 캐글 노트북에서는 설정의 Internet을 켜 주세요.'),
 dict(id='la',no='A',dir='a-titanic',nb='A_titanic',t='타이타닉 생존자 예측',d='승객의 나이, 성별, 객실 등급만 보고 살아남았는지 맞혀 봅니다. 머신러닝의 전체 과정을 처음부터 끝까지 한 번 걸어요.',data='titanic',tags='분류, 결정 트리, 과적합, 교차검증',slug='titanic',src='데이터: Kaggle Titanic 대회',prep='- 캐글 노트북: **Add Input**에서 Titanic 대회를 추가합니다.\n- 내 컴퓨터: `train.csv`, `test.csv`를 `data/titanic` 폴더에 넣습니다.'),
 dict(id='lb',no='B',dir='b-house',nb='B_house_prices',t='집값 예측',d='집의 넓이와 품질로 가격을 맞힙니다. 숫자를 맞히는 회귀와 오차를 재는 법, 로그 변환과 부스팅을 배워요.',data='house-prices',tags='회귀, RMSE, 로그 변환, 부스팅',slug='house-prices-advanced-regression-techniques',src='데이터: Kaggle House Prices 대회(Ames Housing, De Cock 2011)',prep='- 캐글 노트북: **Add Input**에서 House Prices 대회를 추가합니다.\n- 내 컴퓨터: `train.csv`, `test.csv`를 `data/house-prices` 폴더에 넣습니다.'),
 dict(id='lc',no='C',dir='c-digits',nb='C_digits_deep_learning',t='손글씨 숫자 인식',d='신경망을 직접 만들어 손글씨를 읽게 합니다. 딥러닝의 원리를 손으로 익힌 다음 PyTorch로 캐글에 도전해요.',data='',tags='딥러닝, 신경망, 경사 하강법, CNN',slug='digit-recognizer',src='데이터: scikit-learn 손글씨 숫자(UCI), Kaggle Digit Recognizer',prep='- 앞부분은 데이터를 따로 받지 않아도 됩니다.\n- 마지막 PyTorch 부분: 캐글에서 **Add Input**으로 Digit Recognizer 대회를 추가합니다.')]
fmt=HtmlFormatter(nowrap=True);E=html.escape
LOGO='<svg viewBox="0 0 26 26" aria-hidden="true"><rect x="1" y="15" width="6" height="10" fill="#7db1ee"/><rect x="10" y="9" width="6" height="16" fill="#257de0"/><rect x="19" y="1" width="6" height="24" fill="#12304a"/></svg>'
def page(path,title,desc,main,root,cur='',lesson=None,data='',js=(),tail='',src=''):
    nav=''.join(f'<a href="{root}{u}"{" aria-current=page" if cur==u else ""}>{n}</a>' for u,n in [('#course','수업'),('practice/','실습장'),('glossary/','용어집'),('scores/','내 성적')])
    s=f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website"><meta property="og:locale" content="ko_KR">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;600;700&family=JetBrains+Mono&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}style.css"></head>
<body data-root="{root}" data-lesson="{lesson or ''}" data-data="{data}">
<a class="skip" href="#main">본문으로 건너뛰기</a>
<header class="top"><div><a class="brand" href="{root}">{LOGO}캐글 첫걸음</a><nav aria-label="주 메뉴">{nav}</nav></div></header>
<script src="{root}assets/store.js"></script>
{main}
<footer><div>{f"<p>{E(src)}</p>" if src else ""}<p>진도와 점수는 이 브라우저에만 저장되며 서버로 보내지 않습니다.</p><p><a href="{REPO}">GitHub 저장소</a>에서 노트북을 내려받고 의견을 남길 수 있어요.</p></div></footer>
{''.join(f'<script src="{root}assets/{j}.js"></script>' for j in js)}{tail}
</body></html>
'''
    p=DOC/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8',newline='\n')
def MD(s):
    s=markdown.markdown(s,extensions=['tables','sane_lists'])
    return s.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
def cell(s,k,alt=''):return f'<div class="cell" data-k="{k}"{f" data-alt={chr(34)}{E(alt)}{chr(34)}" if alt else ""}><pre><code>{highlight(s,PythonLexer(),fmt)}</code></pre></div>'
def MA(s):
    return ''.join(cell(p.rstrip(),'try') if i%2 else MD(p) for i,p in enumerate(re.split(r'```python answer\n(.*?)```',s,flags=re.S)))
PAT=re.compile(r'^```python (run|kaggle)(?: alt=([^\n]*))?\n(.*?)^```\n|^@@fig (\w+) \| (.*?)\n|^:::(\w+) (.*?)\n(.*?)^:::(?:\n|\Z)',re.S|re.M)
def parse(s):
    o=[];pos=0
    for m in PAT.finditer(s):
        if s[pos:m.start()].strip():o.append(('md',s[pos:m.start()].strip()))
        if m[1]:o.append(('code',m[1],m[2] or '',m[3].rstrip()))
        elif m[4]:o.append(('fig',m[4],m[5]))
        else:o.append(('box',m[6],m[7],m[8].strip()))
        pos=m.end()
    if s[pos:].strip():o.append(('md',s[pos:].strip()))
    return o
def execute(nb):NotebookClient(nb,timeout=1200,resources={'metadata':{'path':str(WORK)}}).execute()
extra={'l0':'','la':'''import json
def w(n):
    t_=tree.tree_
    if t_.children_left[n]<0: return {"p":round(float(t_.value[n][0][1]),3),"n":int(t_.n_node_samples[n])}
    return {"f":X.columns[t_.feature[n]],"t":round(float(t_.threshold[n]),3),"l":w(t_.children_left[n]),"r":w(t_.children_right[n])}
print(json.dumps(w(0)))''','lb':'''import json
print(json.dumps({"b":float(log_model.intercept_),"w":dict(zip(features,map(float,log_model.coef_)))}))''','lc':''}
for li,le in enumerate(L):
    src=(HERE/f'{le["id"]}.md').read_text(encoding='utf-8');toks=parse(src);q=Q[le['id']];url=f'{SITE}{le["dir"]}/'
    nb=nbf.v4.new_notebook();nb.metadata={'kernelspec':{'name':'python3','display_name':'Python 3','language':'python'},'language_info':{'name':'python'}};C=nb.cells
    md=lambda s:C.append(nbf.v4.new_markdown_cell(s))
    md(f'# {le["no"]}{"편" if le["no"]=="준비" else "."} {le["t"]}\n\n{le["d"]}\n\n위에서부터 한 칸씩 **Shift + Enter**로 실행하세요. 그림과 자동 채점 퀴즈는 [웹 교재]({url})에 있어요.\n\n**데이터 준비**\n{le["prep"]}')
    for t in toks:
        if t[0]=='md':md(re.sub(r'^(#+) ',r'#\1 ',t[1],flags=re.M))
        elif t[0]=='code':C.append(nbf.v4.new_code_cell(t[3]))
        elif t[0]=='fig':md(f'> 그림: {t[2]} ([웹 교재에서 보기]({url}#fig-{t[1]}))')
        else:
            _,k,ti,b=t;lab={'concept':'새 개념: ','try':'','warn':'주의: '}[k]
            if k=='try':
                a,z=re.split(r'^---$',b,flags=re.M);md(f'### {lab}{ti}\n\n{a.strip()}');C.append(nbf.v4.new_code_cell('# 여기에 직접 써 보세요\n'))
                md(f'<details><summary><b>답 보기</b></summary>\n\n{z.replace("```python answer","```python").strip()}\n\n</details>')
            else:md(f'### {lab}{ti}\n\n{b}')
    md('## 확인 문제: 단답형 10문제 (각 5점)\n\n'+'\n'.join(f'{i}. {x[0]}' for i,x in enumerate(q['short'],1)))
    md('<details><summary><b>단답형 정답 보기</b></summary>\n\n'+'\n'.join(f'{i}. **{x[2]}** {x[3]}' for i,x in enumerate(q['short'],1))+'\n\n</details>')
    md('## 확인 문제: 서술형 5문제 (각 10점)')
    for i,x in enumerate(q['essay'],1):
        md(f'**{i}. {x[0]}**\n\n(여기를 두 번 눌러 답을 쓰세요)');md('<details><summary><b>모범 답안과 채점 기준</b></summary>\n\n'+x[1]+'\n\n'+'\n'.join(f'- {a} ({p}점)' for a,p in x[2])+'\n\n</details>')
    for i,c in enumerate(C):c['id']=f'{le["id"]}{i:03d}'
    execute(nb)
    for c in C:
        c.metadata.pop('execution',None)
        if c.cell_type=='code':
            o=[]
            for x in c.outputs:
                if o and x.output_type==o[-1].output_type=='stream' and x.name==o[-1].name:o[-1].text+=x.text
                else:o.append(x)
            c.outputs=o
    (ROOT/'notebooks').mkdir(parents=True,exist_ok=True);nbf.write(nb,ROOT/f'notebooks/{le["nb"]}.ipynb')
    # 답안 코드 검증과 데모용 값
    v=nbf.v4.new_notebook();ans=re.findall(r'```python answer\n(.*?)```',src,re.S)
    v.cells=[nbf.v4.new_code_cell(t[3]) for t in toks if t[0]=='code' and t[1]=='run']+[nbf.v4.new_code_cell(a) for a in ans]+[nbf.v4.new_code_cell(extra[le['id']] or 'print()')];execute(v)
    val=v.cells[-1].outputs[0]['text'].strip() if v.cells[-1].outputs else ''
    demo=getattr(demos,le['id']).replace('__TREE__',val)
    if le['id']=='lb':
        rows=[('OverallQual','전체 품질',1,10,6),('GrLivArea','지상 생활 면적',40,300,140),('TotalBsmtSF','지하 면적',0,250,95),('GarageCars','차고에 들어가는 차',0,4,2),('YearBuilt','지은 해',1880,2010,1975),('FullBath','욕실',0,3,2)]
        demo=demo.replace('__COEF__',val).replace('__SL__',''.join(f'<label for="{i}">{n} <output id="{i}o"></output></label><input type="range" id="{i}" min="{a}" max="{b}" value="{c}">' for i,n,a,b,c in rows))
    od=DOC/le['dir'];(od/'img').mkdir(parents=True,exist_ok=True)
    if le['id']=='lc':
        j=json.loads((HERE/'digitnet.json').read_text());demo=demo.replace('__ACC__',f'{j["acc"]*100:.0f}');shutil.copy(HERE/'digitnet.json',od/'digitnet.json')
    body='';toc=[];n=0;runs=iter([c for c in C if c.cell_type=='code' and not c.source.startswith('# 여기에')])
    for t in toks:
        if t[0]=='md':
            h=re.sub(r'<h2>(.*?)</h2>',r'<h3>\1</h3>',MD(t[1]))
            def hh(m):
                k,ti=m[1].split('. ',1);toc.append((f's{k}',ti));return ('</section>' if len(toc)>1 else '')+f'<section id="s{k}"><h2><span class="num">{k}</span>{ti}</h2>'
            body+=re.sub(r'<h1>(.*?)</h1>',hh,h)
        elif t[0]=='fig':body+=f'<figure id="fig-{t[1]}"><div class="scroll" tabindex="0" role="group" aria-label="그림">{F[t[1]]}</div><figcaption>{E(t[2])}</figcaption></figure>'
        elif t[0]=='box':
            _,k,ti,b=t
            if k=='try':
                a,z=re.split(r'^---$',b,flags=re.M);w='생각해' not in ti
                body+=f'<div class="box try"><h4>{ti}</h4>{MA(a)}{cell("# 여기에 직접 써 보세요","try") if w else ""}<details><summary>답 보기</summary>{MA(z)}</details></div>'
            else:body+=f'<div class="box {k}"><h4><b>{ {"concept":"새 개념","warn":"주의"}[k]}</b>{ti}</h4>{MA(b)}</div>'
        else:
            c=next(runs);assert c.source==t[3];k='norun' if t[1]=='kaggle' else 'extra' if '추가 예제' in t[3] else 'code'
            body+=cell(t[3],k,t[2]);o=''
            for x in c.outputs:
                if x.output_type=='stream':assert x.name=='stdout',x.text;o+=f'<pre>{E(x.text)}</pre>'
                elif 'image/png' in x.data:
                    assert t[2],t[3][:60];n+=1;(od/f'img/plot{n}.png').write_bytes(base64.b64decode(x.data['image/png']));W,Hh=Image.open(od/f'img/plot{n}.png').size;o+=f'<img src="img/plot{n}.png" alt="{E(t[2])}" width="{W}" height="{Hh}" loading="lazy">'
                elif 'text/html' in x.data:o+='<div class="scroll">'+re.sub(r'<style.*?</style>','',x.data['text/html'],flags=re.S).replace(' border="1"','')+'</div>'
                else:o+=f'<pre>{E(x.data["text/plain"])}</pre>'
            if o:body+=f'<div class="out"><span class="outl">{"캐글에서 실행하면 나오는 결과의 예" if k=="norun" else "미리 실행해 둔 결과"}</span>{o}</div>'
    toc.append(('s-quiz','확인 문제와 점수'))
    qj=json.dumps(dict(short=[dict(q=a,accept=b,show=c,why=d) for a,b,c,d in q['short']],essay=[dict(q=a,model=b,rubric=c) for a,b,c in q['essay']]),ensure_ascii=False).replace('<','\\u003c')
    body+=f'</section><section id="s-quiz"><h2>확인 문제와 점수</h2><p>단답형 50점, 서술형 50점으로 모두 100점입니다. 쓴 답은 자동으로 저장되니 나중에 이어서 풀어도 돼요.</p><div id="quiz"></div><script type="application/json" id="quiz-data">{qj}</script></section>'
    pv=f'<a href="../{L[li-1]["dir"]}/">이전: {L[li-1]["t"]}</a>' if li else '<a href="../">처음으로</a>'
    nx=f'<a href="../{L[li+1]["dir"]}/">다음: {L[li+1]["t"]}</a>' if li<len(L)-1 else '<a href="../scores/">내 성적 보기</a>'
    links=f'<a href="{REPO}/blob/main/notebooks/{le["nb"]}.ipynb">실습 노트북 열기</a>'+(f'<a href="https://www.kaggle.com/competitions/{le["slug"]}">캐글 대회 페이지</a>' if 'slug' in le else '')
    main=f'''<div class="hero"><div class="in"><p class="crumb">{le["no"]}편</p><h1>{le["t"]}</h1><p>{le["d"]}</p><div class="links">{links}</div>{demo}</div></div>
<div class="wrap"><nav class="toc" aria-label="이 수업의 차례"><div id="prog"><span></span><progress value="0" max="1" aria-label="실습 진도"></progress></div><ol>{"".join(f'<li><a href="#{a}">{b}</a></li>' for a,b in toc)}</ol></nav><main id="main">{body}<div class="next">{pv}{nx}</div></main></div>'''
    spy='''<script>{const A=[...document.querySelectorAll(".toc a")],o=new IntersectionObserver(s=>s.forEach(e=>{if(e.isIntersecting)A.forEach(a=>a.parentNode.classList.toggle("on",a.hash=="#"+e.target.id))}),{rootMargin:"-12% 0px -80%"});document.querySelectorAll("main section").forEach(s=>o.observe(s))}</script>'''
    page(f'{le["dir"]}/index.html',f'{le["t"]} | 캐글 첫걸음',le['d'],main,'../',lesson=le['id'],data=le['data'],js=('runner','quiz'),tail=spy,src=le['src']);print(le['id'],n,'plots',len(toks))
# 첫 화면
first='''# 공부 시간과 점수를 보고 규칙을 찾아봅시다
hours = [1, 2, 3, 4, 5]
score = [52, 58, 61, 70, 74]

mh = sum(hours) / 5
ms = sum(score) / 5
up = sum((h - mh) * (s - ms) for h, s in zip(hours, score))
a = up / sum((h - mh) ** 2 for h in hours)

print(f"1시간 더 공부하면 약 {a:.1f}점 올라요")
print(f"6시간 공부하면 {ms + a * (6 - mh):.0f}점쯤")'''
li=''.join(f'<li><div class="l">{x["no"]}</div><div><strong>{x["t"]}</strong><span>{x["tags"]}</span></div><span class="me" data-id="{x["id"]}">아직 시작하지 않았어요</span><a class="btn" href="{x["dir"]}/">{"시작하기"}</a></li>' for x in L)
li+=''.join(f'<li class="soon"><div class="l">{a}</div><div><strong>{b}</strong><span>{c}</span></div><span>준비 중</span></li>' for a,b,c in [('D','스페이스십 타이타닉','특성 공학, 모델 비교와 조정'),('E','재난 트윗 분류','글을 숫자로 바꾸는 자연어 처리')])
home=f'''<div class="hero"><div class="in homehero"><div><h1>캐글을 처음부터, 브라우저에서 바로</h1><p>데이터 분석에서 머신러닝, 딥러닝까지 고등학생 눈높이로 차근차근 배웁니다. 설치도 로그인도 필요 없어요. 코드 칸의 실행 단추를 눌러 보세요.</p><div class="links"><a class="btn" id="go" href="0-data/">첫 수업 시작하기</a><a href="#course">수업 목록 보기</a></div></div><div>{cell(first,"free")}<div class="out"><span class="outl">미리 실행해 둔 결과</span><pre>1시간 더 공부하면 약 5.6점 올라요
6시간 공부하면 80점쯤</pre></div></div></div></div>
<main class="page" id="main" style="max-width:1120px"><h2 id="course">수업 목록</h2><ol class="course">{li}</ol>
<h2>배우는 순서</h2><figure><div class="scroll" tabindex="0" role="group" aria-label="배우는 순서 그림">{F["path"]}</div></figure>
<h2>수업 한 편은 이렇게 공부해요</h2><ol><li><b>읽고 실행하기.</b> 설명을 읽고 코드를 바로 실행합니다. 숫자를 바꿔 보며 무엇이 달라지는지 살펴보세요.</li><li><b>직접 써 보기.</b> 빈칸에 코드를 쓴 다음 답과 비교합니다.</li><li><b>확인 문제 풀기.</b> 단답형 10문제는 자동으로 채점되고, 서술형 5문제는 모범 답안과 기준을 보며 스스로 채점합니다.</li><li><b>캐글에 도전하기.</b> 브라우저에서 만든 답안 파일을 내려받아 캐글에 제출합니다.</li></ol>
<h2>믿고 배울 수 있도록</h2><div class="trust"><div><h3>실행해서 확인한 결과</h3><p>교재의 숫자와 그래프는 모두 코드를 실제로 실행해 얻었습니다. 도구의 버전이 다르면 끝자리가 조금 다를 수 있어요.</p></div><div><h3>한계까지 함께 설명</h3><p>점수가 왜 흔들리는지, 상관관계를 어디까지 믿을 수 있는지도 가르칩니다.</p></div><div><h3>출처를 밝힌 데이터</h3><p>공개된 실제 데이터를 쓰고 수업마다 출처를 적었습니다. 직접 만든 연습용 숫자는 추가 예제라고 표시해요.</p></div></div>
<h2>선생님께</h2><p>학생이 저장한 점수 파일을 모으면 <a href="scores/#teacher">학급 점수표</a>를 만들고 엑셀에서 열 수 있는 파일로 저장할 수 있어요. 수업 운영 예시는 <a href="{REPO}#readme">저장소 안내문</a>에 있습니다.</p></main>'''
htail='''<script>for(const s of document.querySelectorAll(".me")){const l=Store.data.lessons[s.dataset.id];if(!l||(!l.cells.length&&!l.best))continue;s.textContent=`실습 ${Math.min(l.cells.length,l.total||0)}/${l.total||0}칸`+(l.best?`, 최고 ${l.best.total}점`:"");s.nextElementSibling.textContent="이어서 하기"}
{const D=document.querySelectorAll(".course li:not(.soon)"),n=[...D].find(x=>!Store.data.lessons[x.querySelector(".me").dataset.id]?.best);if(n&&n!==D[0]||D[0].querySelector(".btn").textContent!="시작하기"){go.textContent="이어서 공부하기";go.href=(n||D[0]).querySelector(".btn").getAttribute("href")}}</script>'''
page('index.html','캐글 첫걸음: 브라우저에서 배우는 데이터 분석과 머신러닝','고등학생 눈높이로 데이터 분석, 머신러닝, 딥러닝을 배우는 캐글 입문 교재. 설치 없이 브라우저에서 바로 실습하고 점수를 확인하세요.',home,'./',js=('runner',),tail=htail)
# 실습장
S={'빈 종이':('','# 자유롭게 써 보세요. Shift + Enter로 실행됩니다.\nprint("안녕, 데이터!")'),'펭귄 그래프':('penguins','import pandas as pd\nimport matplotlib.pyplot as plt\n\ndf = pd.read_csv("data/penguins.csv")\nfor name, g in df.groupby("species"):\n    plt.scatter(g["flipper_length_mm"], g["body_mass_g"], label=name)\nplt.xlabel("Flipper (mm)")\nplt.ylabel("Mass (g)")\nplt.legend()\nplt.show()'),'타이타닉 모델':('titanic','import pandas as pd\nfrom sklearn.ensemble import RandomForestClassifier\nfrom sklearn.model_selection import cross_val_score\n\ndf = pd.read_csv("data/titanic/train.csv")\nX = pd.DataFrame({\n    "sex": (df["Sex"] == "female").astype(int),\n    "pclass": df["Pclass"],\n    "age": df["Age"].fillna(df["Age"].median()),\n})\n# 단서를 더 넣어 점수를 올려 보세요\nmodel = RandomForestClassifier(max_depth=5, random_state=42)\nprint(cross_val_score(model, X, df["Survived"], cv=5).mean().round(3))'),'집값 살펴보기':('house-prices','import pandas as pd\n\ndf = pd.read_csv("data/house-prices/train.csv")\ndf.groupby("OverallQual")["SalePrice"].agg(["count", "median"])'),'손글씨 신경망':('','from sklearn.datasets import load_digits\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.neural_network import MLPClassifier\n\nX, y = load_digits(return_X_y=True)\na, b, c, d = train_test_split(X / 16, y, random_state=42)\nnet = MLPClassifier(hidden_layer_sizes=(32,), max_iter=500, random_state=42)\nnet.fit(a, c)\nprint("정확도:", round(net.score(b, d), 3))')}
pr=f'''<main class="page" id="main"><h1>실습장</h1><p>배운 것을 마음껏 시험해 보는 곳이에요. 예제를 골라 고쳐 쓰거나, 내 CSV 파일을 넣어 분석해 보세요. 쓰던 코드는 자동으로 저장됩니다.</p>
<div class="row"><label for="ex"><b>예제 고르기</b></label><select id="ex" style="font:inherit;padding:8px 12px;border:1.5px solid #8ba2b5;border-radius:4px;background:#fff;color:inherit">{''.join(f'<option>{k}</option>' for k in S)}</select><input type="file" id="up" accept=".csv" multiple class="vh"><label class="btn line" for="up">내 CSV 넣기</label><span id="upm" role="status"></span></div>
{cell(S['빈 종이'][1],'free')}<div class="out" hidden></div>
<h2>쓸 수 있는 도구</h2><p>pandas, NumPy, matplotlib, scikit-learn, SciPy를 쓸 수 있어요. PyTorch와 TensorFlow는 브라우저에서 실행되지 않으니 캐글 노트북을 이용하세요. 그래프 안의 글자는 영어로 써야 깨지지 않습니다.</p><p>넣은 파일은 이 브라우저 안에서만 쓰이고 밖으로 보내지 않아요.</p></main>'''
pt='''<script>{const S=__S__,c=Runner.cells[0],K="kaggle-playground";let v;try{v=localStorage.getItem(K)}catch{}if(v)c.set(v);c.root.querySelector("textarea").addEventListener("input",()=>{try{localStorage.setItem(K,c.get())}catch{}});
ex.onchange=()=>{const[d,t]=S[ex.value];document.body.dataset.data=d;c.set(t);c.done=false;try{localStorage.setItem(K,t)}catch{}};document.body.dataset.data="penguins";
const use=()=>{const t=c.get();document.body.dataset.data=Object.keys(Runner.DATA).filter(k=>Runner.DATA[k].some(([p])=>t.includes(p))).join(" ")};c.root.addEventListener("click",use,true);c.root.addEventListener("keydown",use,true);use();
up.onchange=async()=>{upm.textContent="넣는 중이에요.";const n=[];for(const f of up.files){const r=await Runner.put(f.name,new Uint8Array(await f.arrayBuffer()));if(!r.fail)n.push(f.name)}upm.textContent=n.length?`pd.read_csv("${n[0]}")처럼 불러오세요.`:"파일을 넣지 못했어요. 인터넷 연결을 확인하세요."}}</script>'''.replace('__S__',json.dumps(S,ensure_ascii=False).replace('<','\\u003c'))
page('practice/index.html','실습장 | 캐글 첫걸음','설치 없이 브라우저에서 파이썬과 데이터 분석을 연습하는 곳',pr,'../','practice/',js=('runner',),tail=pt)
# 용어집
nm={x['dir']:x for x in L}
g=''.join(f'<div class="t"><dt>{E(a)}</dt><dd>{E(b)}</dd><dd><a href="../{c}/">{nm[c]["no"]}편에서 배워요</a></dd></div>' for a,b,c in sorted(G,key=lambda x:(x[0][0].isascii(),x[0])))
page('glossary/index.html','용어집 | 캐글 첫걸음','데이터 분석과 머신러닝, 딥러닝 용어를 쉬운 말로 풀이',f'''<main class="page" id="main"><h1>용어집</h1><p>수업에 나온 용어 {len(G)}개를 쉬운 말로 풀었어요.</p><div class="field"><label for="f">용어 찾기</label><input id="f" type="search" placeholder="예: 과적합"></div><p id="none" hidden role="status">찾는 용어가 없어요. 다른 말로 찾아보세요.</p><dl class="gl">{g}</dl></main>''','../','glossary/',tail='<script>f.oninput=()=>{const q=f.value.trim().toLowerCase();let n=0;for(const t of document.querySelectorAll(".t")){const y=t.textContent.toLowerCase().includes(q);t.hidden=!y;n+=y}none.hidden=n>0}</script>')
# 성적
page('scores/index.html','내 성적 | 캐글 첫걸음','수업별 진도와 퀴즈 점수를 확인하고 학급 점수표를 만드는 곳',f'''<main class="page" id="main"><h1>내 성적</h1><p id="avg"></p><div class="scroll"><table id="mine" style="width:100%"><thead><tr><th>수업</th><th></th><th>최고 점수</th><th>단답형</th><th>서술형</th><th>푼 횟수</th><th>실습</th></tr></thead><tbody></tbody></table></div>
<p>단답형은 자동으로 채점하고, 서술형은 채점 기준을 보며 스스로 매긴 점수예요.</p>
<h2>점수 파일 만들기</h2><p>선생님께 점수를 낼 때 사용하세요. 이름과 반은 이 브라우저와 저장한 파일에만 남습니다.</p><div class="field"><label for="klass">반</label><input id="klass" placeholder="예: 2-3" maxlength="20"></div><div class="field"><label for="name">이름</label><input id="name" placeholder="예: 김민지" maxlength="40"></div><div class="row"><button class="btn" type="button" id="export">점수 파일 저장하기</button><button class="plain" type="button" id="wipe">내 기록 지우기</button><span id="msg" role="status"></span></div>
<h2 id="teacher">선생님용: 학급 점수 모아보기</h2><p>학생들이 낸 점수 파일을 한꺼번에 고르면 표로 정리해 드려요. 파일은 이 컴퓨터 안에서만 읽습니다.</p><div class="row"><input type="file" id="files" accept=".json" multiple class="vh"><label class="btn" for="files">학생 점수 파일 고르기</label><span id="tmsg" role="status"></span></div>
<div class="scroll"><table id="class" hidden style="width:100%"><thead><tr><th>반</th><th>이름</th>{''.join(f'<th>{x["no"]}편</th>' for x in L)}<th>평균</th></tr></thead><tbody></tbody></table></div><div class="row" id="tbtn" hidden><button class="btn" type="button" id="csv">엑셀용 파일로 저장하기</button><button class="plain" type="button" id="clear">표 비우기</button></div>
<div class="note"><p>점수 파일은 학생이 고칠 수 있고 서술형은 자기 채점이에요. 성적에 반영하기보다 학습 확인용으로 쓰는 것이 알맞습니다.</p></div></main>''','../','scores/',js=('scores',))
page('404.html','페이지를 찾을 수 없어요 | 캐글 첫걸음','찾는 페이지가 없습니다','<main class="page" id="main"><h1>페이지를 찾을 수 없어요</h1><p>주소가 바뀌었거나 잘못 적힌 것 같아요. 첫 화면에서 수업을 골라 주세요.</p><a class="btn" href="/Kaggle-Knowhow/">첫 화면으로</a></main>','/Kaggle-Knowhow/')
shutil.copytree(HERE/'assets',DOC/'assets',dirs_exist_ok=True);shutil.copy(HERE/'style.css',DOC/'style.css')
(DOC/'favicon.svg').write_text(LOGO.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" '));(DOC/'.nojekyll').write_text('')
(DOC/'data').mkdir(exist_ok=True);shutil.copy(WORK/'data/penguins.csv',DOC/'data/penguins.csv')
urls=['']+[x['dir']+'/' for x in L]+['practice/','glossary/','scores/']
(DOC/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in urls)+'</urlset>\n')
