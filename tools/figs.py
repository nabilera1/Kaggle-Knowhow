I='#12304a';S='#4c6478';B='#257de0';O='#f47230';P='#e4effa';L='#b9cbdb';Q='#fdeadf'
def T(x,y,s,z=15,f=I,a='middle',w=400):return f'<text x="{x}" y="{y}" font-size="{z}" fill="{f}" text-anchor="{a}" font-weight="{w}">{s}</text>'
def R(x,y,w,h,f=P,s='none',r=6,x2=''):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="1.5" {x2}/>'
def A(x1,y1,x2,y2,c=S):return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="2" marker-end="url(#ah)"/>'
def svg(w,h,b,t):return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{t}"><defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{S}"/></marker></defs>{b}</svg>'
F={}
b='';st=[('문제 이해','무엇을 맞힐까'),('데이터 보기','표와 빈칸 확인'),('단서 찾기','그래프로 비교'),('다듬기','빈칸·글자 처리'),('학습과 검증','모델과 연습 시험'),('제출','답안 올리기')]
for i,(a,c) in enumerate(st):
    x=8+i*120;d=i==4;b+=R(x,40,104,74,B if d else P)+T(x+52,72,a,16,'#fff' if d else I,w=700)+T(x+52,96,c,12.5,'#fff' if d else S)
    if i<5:b+=A(x+105,77,x+119,77)
b+=f'<path d="M540 116 V150 H420 V120" fill="none" stroke="{S}" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#ah)"/>'+T(480,172,'점수가 아쉬우면 다시 다듬기',13.5,S)
F['flow']=svg(724,185,b,'문제 이해, 데이터 보기, 단서 찾기, 다듬기, 학습과 검증, 제출의 여섯 단계').replace('0 0 724 185','0 32 724 148')
def tab(x,y,cols,rows,hi=None,wid=66):
    s=''
    for j,c in enumerate(cols):
        s+=R(x+j*wid,y,wid,30,I,'#fff',0)+T(x+j*wid+wid/2,y+20,c,13,'#fff',w=700)
        for i,r in enumerate(rows):
            h=hi and hi(i,j);s+=R(x+j*wid,y+30+i*30,wid,30,h or '#fff',L,0)+T(x+j*wid+wid/2,y+50+i*30,r[j],14,w=700 if h else 400)
    return s
F['traintest']=svg(720,215,T(150,24,'train.csv (문제집)',16,w=700)+tab(18,40,['성별','등급','나이','생존'],[['남','3','22','0'],['여','1','38','1'],['여','3','26','1']],lambda i,j:P if j==3 else None)+T(150,190,'답이 있어서 공부할 수 있어요',13.5,S)+A(302,100,400,100)+T(350,86,'규칙을 배워서',13,S)+T(350,124,'답을 채우기',13,S)+T(560,24,'test.csv (시험지)',16,w=700)+tab(428,40,['성별','등급','나이','생존'],[['남','3','34','?'],['여','3','47','?'],['남','2','62','?']],lambda i,j:Q if j==3 else None)+T(560,190,'물음표를 예측해서 제출해요',13.5,S),'train에는 생존 열이 있고 test에는 물음표로 비어 있다')
F['fill']=svg(720,205,T(120,24,'채우기 전',16,w=700)+tab(20,40,['승객','나이','요금'],[['가','22','7.3'],['나','빈칸','8.5'],['다','35','53.1'],['라','빈칸','8.1']],lambda i,j:Q if j==1 and i in(1,3) else None)+A(255,115,440,115)+T(347,100,'나이의 중앙값',14,S)+T(347,140,'28로 채우기',15,w=700)+T(590,24,'채운 뒤',16,w=700)+tab(490,40,['승객','나이','요금'],[['가','22','7.3'],['나','28','8.5'],['다','35','53.1'],['라','28','8.1']],lambda i,j:P if j==1 and i in(1,3) else None),'나이의 빈칸을 중앙값 28로 채운 표')
F['split']=svg(720,170,R(20,20,680,40,I)+T(360,46,'답을 아는 승객 891명 (train.csv)',16,'#fff',w=700)+A(280,62,280,92)+A(628,62,628,92)+R(20,96,540,44,P)+T(290,124,'공부용 712명 (80%)',16,w=700)+R(566,96,134,44,O)+T(633,124,'시험용 179명',15,I,w=700)+T(290,162,'모델이 보고 배워요',13.5,S)+T(633,162,'숨겨 뒀다가 채점',13.5,S),'891명을 712명과 179명으로 나눈다')
def N(x,y,s,f=P,c=I):return R(x-80,y,160,44,f)+T(x,y+28,s,15,c,w=700)
F['tree']=svg(720,270,N(360,10,'지금 비가 오나요?')+A(310,56,190,100)+A(410,56,530,100)+T(225,78,'예',14,S)+T(495,78,'아니요',14,S)+N(180,104,'우산 챙기기',B,'#fff')+N(540,104,'비 예보가 있나요?')+A(500,150,430,194)+A(580,150,625,194)+T(445,170,'예',14,S)+T(636,170,'아니요',14,S)+N(410,200,'우산 챙기기',B,'#fff')+N(630,200,'그냥 가기',Q),'비가 오는지, 예보가 있는지 묻는 결정 트리')
b=R(270,8,180,36,I)+T(360,32,'새 승객 한 명',15,'#fff',w=700)
for i,v in enumerate([1,1,0,1,0]):
    x=80+i*140;b+=A(360,46,x,82)+f'<path d="M{x} 86L{x+36} 140H{x-36}Z" fill="{P}" stroke="{L}" stroke-width="1.5"/>'+R(x-5,140,10,14,S,r=0)+T(x,130,f'{i+1}번',13)+R(x-38,162,76,30,B if v else Q)+T(x,182,'생존' if v else '사망',14,'#fff' if v else I,w=700)+A(x,194,360+(x-360)*.25,224)
b+=R(240,228,240,40,B)+T(360,254,'생존 3표, 사망 2표 → 생존',15,'#fff',w=700)
F['forest']=svg(720,280,b,'다섯 트리가 투표해 3대 2로 생존을 고른다')
b=''
for i in range(5):
    y=34+i*36;b+=T(12,y+21,f'{i+1}번째',14,a='start',w=700)
    for j in range(5):
        t=i==j;b+=R(80+j*104,y,98,30,O if t else P,r=3)+T(129+j*104,y+20,'시험' if t else '공부',13.5,I,w=700 if t else 400)
    b+=A(606,y+15,628,y+15)+T(666,y+20,f'점수 {i+1}',14)
b+=''.join(T(129+j*104,22,f'묶음 {j+1}',13,S) for j in range(5))+T(360,240,'다섯 점수의 평균 = 이 모델의 실력',15,w=700)
F['folds']=svg(720,254,b,'5겹 교차검증: 매번 다른 묶음을 시험용으로 쓴다')
import numpy as np
b='';
for i,(a,c,d) in enumerate([('준비편','데이터 분석','표, 그래프, 통계'),('A편','분류','타이타닉 생존자'),('B편','회귀','집값'),('C편','딥러닝','손글씨 숫자')]):
    x=8+i*182;f=[P,'#cfe2f8','#7db1ee',B][i];h=i*16;b+=R(x,60-h,158,92+h,f)+T(x+79,90-h,a,14,S if i<2 else I if i==2 else '#fff')+T(x+79,116-h,c,20,I if i<3 else '#fff',w=700)+T(x+79,140-h,d,14,S if i<2 else I if i==2 else '#fff')
    if i<3:b+=A(x+160,130,x+180,130)
F['path']=svg(724,170,b,'데이터 분석에서 분류, 회귀, 딥러닝으로 이어지는 학습 길')
F['table']=svg(720,215,tab(150,40,['종','섬','날개(mm)','몸무게(g)'],[['Adelie','Torgersen','181','3750'],['Adelie','Torgersen','186','3800'],['Gentoo','Biscoe','221','6300']],lambda i,j:'#cfe2f8' if i==1 and j==3 else (P if i==1 or j==3 else None),105)+T(620,120,'행: 한 마리',15,a='start',w=700)+A(612,115,576,115)+T(517,24,'열: 한 가지 정보',15,w=700)+T(360,190,'행과 열이 만나는 칸 = 그 펭귄의 몸무게',14,S),'행은 펭귄 한 마리, 열은 한 가지 정보')
rg=np.random.default_rng(3);b=''
for k,(r_,lab) in enumerate([(.92,'강한 양의 상관'),(-.85,'강한 음의 상관'),(0,'상관 없음')]):
    x0=20+k*240;b+=R(x0,10,200,150,'#fff',L,2);u=rg.normal(size=45);v=r_*u+np.sqrt(1-r_*r_)*rg.normal(size=45)
    rr=np.corrcoef(u,v)[0,1]
    for p,q in zip(u,v):
        if abs(p)<2.3 and abs(q)<2.3:b+=f'<circle cx="{x0+100+p*40:.0f}" cy="{85-q*30:.0f}" r="4" fill="{B}" opacity=".75"/>'
    b+=T(x0+100,186,lab,15,w=700)+T(x0+100,208,f'상관계수 약 {rr:.1f}'.replace('-0.0','0.0'),13.5,S)
F['corr']=svg(720,220,b,'양의 상관, 음의 상관, 상관 없음의 산점도')
b='';st=[('문제 이해','회귀와 채점 방식'),('정답 보기','분포와 로그'),('단서 고르기','상관과 산점도'),('기준 점수','중앙값으로 답하기'),('모델 키우기','직선에서 부스팅'),('제출','달러로 되돌리기')]
for i,(a,c) in enumerate(st):
    x=8+i*120;d=i in(1,4);b+=R(x,10,104,74,B if d else P)+T(x+52,42,a,15,'#fff' if d else I,w=700)+T(x+52,66,c,12,'#fff' if d else S)
    if i<5:b+=A(x+105,47,x+119,47)
F['regflow']=svg(724,95,b,'집값 문제를 푸는 여섯 단계')
b=f'<line x1="60" y1="210" x2="680" y2="210" stroke="{S}" stroke-width="1.5"/><line x1="60" y1="20" x2="60" y2="210" stroke="{S}" stroke-width="1.5"/><line x1="80" y1="185" x2="660" y2="45" stroke="{B}" stroke-width="3"/>'
for x,dy in [(140,-42),(230,30),(320,-22),(410,48),(500,-34),(600,26)]:
    yy=185-(x-80)*140/580;b+=f'<line x1="{x}" y1="{yy:.0f}" x2="{x}" y2="{yy+dy:.0f}" stroke="{O}" stroke-width="2.5" stroke-dasharray="4 3"/><circle cx="{x}" cy="{yy+dy:.0f}" r="6" fill="{I}"/>'
b+=T(425,165,'오차',15,'#a33f0b','start',700)+T(640,36,'예측 직선',14,'#1a5fb0',w=700)+T(370,234,'집의 넓이',14,S)+T(20,14,'가격',14,S,'start')
F['error']=svg(720,244,b,'직선 예측과 실제 점 사이의 세로 거리가 오차')
def axis(y,v,pos,lab):return T(14,y-26,lab,14,a='start',w=700)+f'<line x1="40" y1="{y}" x2="690" y2="{y}" stroke="{S}" stroke-width="2"/>'+''.join(f'<circle cx="{p:.0f}" cy="{y}" r="6" fill="{B}"/>'+T(p,y+26,n,13.5) for n,p in zip(v,pos))
v=['10만','20만','40만','80만 달러'];F['log']=svg(720,200,axis(50,v,[60+x*7.5 for x in(10,20,40,80)],'원래 눈금')+axis(145,v,[135+i*175 for i in range(4)],'로그 눈금')+''.join(T(222+i*175,136,'2배',13,'#a33f0b',w=700) for i in range(3)),'로그 눈금에서는 두 배가 같은 간격')
b=''
for i,(a,e,h) in enumerate([('첫 짐작','남은 오차 40',60),('트리 1','남은 오차 20',80),('트리 2','남은 오차 10',90),('트리 3','남은 오차 5',95)]):
    x=30+i*175;b+=R(x,20,110,130,'#fff',L,2)+R(x,150-h*1.3,110,h*1.3,B if i==3 else '#7db1ee',r=0)+T(x+55,140,str(h),18,'#fff' if i==3 else I,w=700)+T(x+55,174,a,15,w=700)+T(x+55,196,e,13,S)
    if i<3:b+=A(x+116,85,x+168,85)+T(x+142,74,'고치기',12.5,S)
b+=T(712,16,'정답 100',13,'#a33f0b','end',700)
F['boost']=svg(720,205,b,'부스팅은 60, 80, 90, 95로 정답 100에 가까워진다')
b=''
for i,(a,c,x,y) in enumerate([('1. 예측하기','순전파',30,20),('2. 틀린 정도 재기','손실',400,20),('3. 기울기 구하기','역전파',400,130),('4. 조금 고치기','가중치 갱신',30,130)]):
    d=i==2;b+=R(x,y,290,66,B if d else P)+T(x+145,y+29,a,17,'#fff' if d else I,w=700)+T(x+145,y+52,c,14,'#fff' if d else S)
b+=A(324,53,394,53)+A(545,90,545,124)+A(396,163,326,163)+A(175,126,175,92)+T(360,112,'수백 번 되풀이',15,'#a33f0b',w=700)
F['loop']=svg(720,205,b,'예측, 손실, 역전파, 갱신을 되풀이하는 학습 고리')
from sklearn.datasets import load_digits
im=load_digits().images[3].astype(int);b='';c=26
for i in range(8):
    for j in range(8):
        k=im[i,j];g=255-int(k/16*215);b+=f'<rect x="{40+j*c}" y="{10+i*c}" width="{c}" height="{c}" fill="rgb({g},{g},{g})"/>'+R(440+j*c,10+i*c,c,c,'#fff' if k==0 else P,L,0)+T(453+j*c,28+i*c,str(k),12.5,'#7b93a8' if k==0 else I)
b+=A(270,114,420,114)+T(345,100,'컴퓨터가 보는 모습',13.5,S)+T(144,240,'사람이 보는 숫자 3',14.5,w=700)+T(544,240,'픽셀마다 0~16의 숫자',14.5,w=700)
F['pixel']=svg(720,250,b,'손글씨 3을 8×8 숫자 표로 나타낸 모습')
b=''
for i,(a,w_) in enumerate([('날씨 1','0.6'),('숙제 0','0.3'),('친구 1','0.5')]):
    y=40+i*70;b+=R(20,y-20,96,40,P)+T(68,y+6,a,15,w=700)+A(118,y,290,110+(i-1)*14)+T(195,[62,102,152][i],'×'+w_,14,'#a33f0b',w=700)
b+=f'<circle cx="335" cy="110" r="44" fill="{I}"/>'+T(335,106,'모두 더하기',13,'#fff',w=700)+T(335,126,'1.1 - 0.8',13,'#fff')+A(380,110,440,110)+R(446,76,120,68,'#cfe2f8')+T(506,106,'ReLU',16,w=700)+T(506,128,'음수면 0',13,S)+A(568,110,622,110)+R(628,86,76,48,B)+T(666,116,'0.3',18,'#fff',w=700)+T(335,178,'편향 -0.8',13.5,S)
F['neuron']=svg(720,210,b,'입력에 가중치를 곱해 더하고 ReLU를 통과시키는 뉴런')
b='';la=[(110,6,'입력 64개','픽셀',S),(360,5,'은닉 32개','무늬 조합',I),(610,6,'출력 10개','숫자 0~9의 확률',B)];ys=[[30+j*(150/(n-1)) for j in range(n)] for _,n,*_ in la]
for q in(0,1):
    for y1 in ys[q]:
        for y2 in ys[q+1]:b+=f'<line x1="{la[q][0]}" y1="{y1:.0f}" x2="{la[q+1][0]}" y2="{y2:.0f}" stroke="{L}" stroke-width="1"/>'
for q,(x,n,a,c,f) in enumerate(la):b+=''.join(f'<circle cx="{x}" cy="{y:.0f}" r="11" fill="{f}"/>' for y in ys[q])+T(x,220,a,15,w=700)+T(x,241,c,13.5,S)
F['network']=svg(720,250,b,'입력층 64, 은닉층 32, 출력층 10의 신경망')
fx=lambda x:30+((x-430)/300)**2*130;pts=' '.join(f'{x},{200-(160-((x-430)/300)**2*110-0)*1+0:.0f}' for x in range(110,711,10))
cy=lambda x:40+160-((x-430)/300)**2*110
b='<polyline points="'+' '.join(f'{x},{cy(x):.0f}' for x in range(110,700,10))+f'" fill="none" stroke="{I}" stroke-width="3"/>'
xs=[150,250,320,368,400];
for i,x in enumerate(xs):
    b+=f'<circle cx="{x}" cy="{cy(x)-9:.0f}" r="8" fill="{O}"/>'
    if i<4:b+=A(x+9,cy(x)-10,xs[i+1]-10,cy(xs[i+1])-14)
b+=T(430,226,'손실이 가장 작은 곳',14.5,w=700)+T(172,72,'출발',14,'#a33f0b','start',700)+T(60,40,'손실',14,S)+T(690,226,'가중치',14,S)
F['descent']=svg(720,240,b,'골짜기 아래로 한 걸음씩 내려가는 경사 하강법')
b='';c=26;pat=[[0,0,1,1,0,0],[0,1,1,1,0,0],[0,0,1,1,0,0],[0,0,1,1,0,0],[0,0,1,1,0,0],[0,1,1,1,1,0]]
for i in range(6):
    for j in range(6):b+=R(40+j*c,14+i*c,c,c,'#4c6478' if pat[i][j] else '#fff',L,0)
b+=f'<rect x="{40}" y="{14}" width="{3*c}" height="{3*c}" fill="none" stroke="{O}" stroke-width="4"/>'+f'<rect x="{40+2*c}" y="{14+2*c}" width="{3*c}" height="{3*c}" fill="none" stroke="{O}" stroke-width="2" stroke-dasharray="5 4"/>'+T(118,196,'그림 위로 창을 옮기기',14.5,w=700)
b+=A(212,92,268,92)+R(276,54,150,76,'#cfe2f8')+T(351,88,'필터 3×3',16,w=700)+T(351,112,'곱해서 더하기',13.5,S)+A(432,92,488,92)
for i in range(4):
    for j in range(4):
        s=sum(pat[i+a][j+q]*(q-1) for a in range(3) for q in range(3));b+=R(500+j*36,20+i*36,36,36,B if s>=2 else '#cfe2f8' if s>0 else '#fff',L,0)+T(518+j*36,43+i*36,str(s),13.5,'#fff' if s>=2 else I)
b+=T(572,196,'무늬가 있는 곳의 지도',14.5,w=700)
F['cnn']=svg(720,206,b,'3×3 필터를 옮겨 가며 세로 경계를 찾는다')
