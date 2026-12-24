import numpy as np,pandas as pd
from sklearn.metrics import roc_curve,auc
from scipy.stats import binomtest
from pathlib import Path
r=lambda name: pd.read_csv(Path(__file__).resolve().parent/"results"/name)
d=r('nero_broader_candidate.csv').merge(pd.concat([r('gptzero_ai.csv').rename(columns={'name':'document'}),r('gptzero_human.csv').drop(columns='label')]),on='document',validate='1:1')
assert np.allclose(d.s,d.nero_frozen_score)
d['gpt']=1-d.gptzero_human
d['old']=np.where(d.route=='rewrite',.001+(.23659514347019941-.001)*d.p,d.s)
rng=np.random.default_rng(2340)
a,b=rng.integers(40,size=(2,20000,40))
def boot(v):
 x,y=[v[d.label==i].values for i in (1,0)]
 m=(x[:,None]>y)+.5*(x[:,None]==y)
 return m[a[:,:,None],b[:,None,:]].mean((1,2))
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.colors import HexColor
delta=boot(d.unified_score)-boot(d.gpt)
assert np.allclose(np.quantile(delta,[.025,.975]),[-.030625,.113125])
c=Canvas('NERO_humanized_text.pdf',pagesize=(612,792))
c.setTitle('Detecting humanized AI prose | NERO and GPTZero')
navy='#142D42'; teal='#00736F'; rust='#B14D28'; gray='#496075'; pale='#D6E0E5'
def txt(x,y,s,size=10,font='Helvetica',color=navy,right=False):
 c.setFillColor(HexColor(color));c.setFont(font,size)
 (c.drawRightString if right else c.drawString)(x,792-y,s)
def line(x,y,X,Y,col=pale,w=.6):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,792-y,X,792-Y)
def para(y,s,size=11.5,lead=14.4,cap=False):
 p=Paragraph(s,ParagraphStyle('body',fontName='Helvetica' if cap else 'Times-Roman',fontSize=size,leading=lead,textColor=HexColor(gray if cap else navy)))
 h=p.wrap(504,800)[1];p.drawOn(c,54,792-y-h);return y+h
def title(i,head):
 txt(54,40,'NERO    /    RESULTS',9,'Helvetica-Bold',teal);txt(558,40,'HUMANIZED TEXT     /     0'+str(i),9,'Helvetica-Bold',gray,True)
 line(54,51,558,51,navy,1)
 txt(54,87,head,24,'Times-Bold')
 line(54,750,658,750);txt(54,767,'Long-form authorship detection',9,'Helvetica',gray);txt(558,767,'23 December 2026',9,'Helvetica',gray,True)
def sub(y,s):
 txt(54,y,s,13,'Helvetica-Bold',teal)
title(1,'Detecting AI prose written to sound human')
y=para(103,'We compared NERO and GPTZero on 40 long AI passages written to mimic human prose and 40 historical human texts. At their default settings, GPTZero classified all 80 texts as human and the original NERO classifier detected only one AI passage. Measuring how the text responded to a standardized rewrite increased detection to 35 of 40 AI passages, with one false positive among 40 human controls, at the threshold subsequently frozen for prospective evaluation.',12.3,16)
sub(y+25,'A shared test of long-form prose')
y=para(y+34,'The AI passages were generated without detector feedback and ranged from 60,264 to 68,263 normalized characters. We randomly sampled 40 distinct works from a panel of 111 Project Gutenberg controls, using 70,000 normalized characters per work. GPTZero English 5.0b (2026-11-04-base) received the original text. NERO computed entropy-rate profiles after normalization. All comparisons used the same documents.')
y=para(y+7,'GPTZero assigned a median human probability of 99.9845% to AI passages and 99.9986% to human passages. Even this small difference yielded useful discrimination. Ranking documents by one minus the human probability gave an area under the receiver operating characteristic curve (AUC) of 0.922, compared with 0.869 for the original NERO score and 0.918 for the previously fixed two-stage classifier.')
y+=26
txt(54,y,'Table 1   |   Decisions and ranking on the same 80 documents',11,'Helvetica-Bold')
rows=[('Detector and decision rule','AUC','AI detected','Humans flagged'),('GPTZero, vendor label','0.9219','0 / 40','0 / 40'),('Original NERO, 0.236595','0.8694','1 / 40','0 / 40'),('Original NERO, 0.003','0.8694','17 / 40','4 / 40'),('Earlier two-stage NERO, fixed rule','0.9175','28 / 40','3 / 40'),('Six-feature NERO, secondary 0.5000','0.9600','33 / 40','0 / 40'),('Six-feature NERO, primary 0.48499','0.9600','35 / 40','1 / 40')]
for i,row in enumerate(rows):
 y+=21
 line(54,y-14,558,y-14,navy if i==0 else pale)
 for j,s in enumerate(row):txt([57,335,438,554][j],y,s,10,'Helvetica-Bold' if i in [0,6] else 'Helvetica',teal if i==6 else navy,j>0)
line(54,y+7,558,y+7,navy)
y=para(y+15,'AUC uses continuous scores. The earlier two-stage score retains the original ordering within groups that bypass rewriting. The 0.48499 threshold targeted a 5% false-positive rate on 71 development controls (3 flagged).',9.2,12,True)
sub(y+25,'How much did the rewrite improve detection?')
y=para(y+34,'At the primary cutoff, the six-feature model detected 87.5% of AI passages (exact 95% interval, 73.2–95.8%). At the secondary cutoff of 0.5, it detected 33 passages and flagged no humans. All seven misses bypassed rewriting because of low original scores. The primary cutoff recovered two of these seven. At the secondary cutoff, zero observed false positives still allows a false-positive rate as high as 8.8% (two-sided exact 95% interval).')
y=para(y+7,'The six-feature score exceeded GPTZero by 0.038 AUC units (paired bootstrap 95% interval, −0.031 to 0.113). This interval includes zero. We evaluated several scoring rules on these documents, so the observed advantage requires confirmation on an independent cohort.')
y=para(y+6,'In an earlier panel, all 97 ordinary AI texts exceeded the original threshold. The earlier two-stage rule flagged 12 of 111 human controls. These controls include the 40 sampled here and cannot be counted twice.',10.8,13)
print(y);c.showPage()
title(2,'What changes after a neutral rewrite?')
y=para(103,'The original NERO classifier scored each text using 5,599 features. Scores at or below 0.001 bypassed rewriting as likely human, and scores above 0.236595 bypassed it as likely AI. For the remaining 32 AI and seven human texts, we asked a language model to improve clarity while preserving content, order, voice and approximate length. We compared equal-length normalized prefixes before and after editing.')
y=para(y+7,'Among these 39 texts, the median change in the original classifier’s log odds was +0.67 for AI and −0.80 for humans. The median increase in the second percentile of entropy-rate estimates was also larger for AI (0.220 versus 0.105 bits per character). These differences describe the subset selected for rewriting.')
y+=26
txt(54,y,'Figure 1   |   Discrimination across thresholds',11,'Helvetica-Bold')
top=y+19;bottom=top+121
for j,(mx,lab) in enumerate([(40,'All thresholds'),(4,'Up to four false positives')]):
 x=88+252*j;w=201
 txt(x,top+1,lab,9.5,'Helvetica-Bold');T=top+12
 for i in range(5):
  Y=bottom-(bottom-T)*i/4
  line(x,Y,x+w,Y);txt(x-6,Y+3,str(10*i),8,'Helvetica',gray,True)
  txt(x+w*i/4-3,bottom+11,str(int(mx*i/4)),8,'Helvetica',gray)
 line(x,T,x,bottom,gray);line(x,bottom,x+w,bottom,gray)
 for k,col in [('s','#8895A0'),('old',navy),('gpt',rust),('unified_score',teal)]:
  f,t,_=roc_curve(d.label,d[k],drop_intermediate=False)
  X=x+w*f*40/mx;Y=bottom-(bottom-T)*t
  for i in range(1,len(X)):
   if X[i]<=x+w+.001:line(X[i-1],Y[i-1],X[i],Y[i],col,1.65)
 txt(x+46,bottom+24,'Human texts flagged',9)
c.saveState();c.translate(60,792-bottom+23);c.rotate(90);c.setFont('Helvetica',9);c.drawString(0,0,'AI texts detected');c.restoreState()
for x,col,label in zip([74,187,318,414],['#8895A0',navy,rust,teal],['Original NERO','Earlier two-stage','GPTZero','Six-feature NERO']):
 line(x,bottom+40,x+15,bottom+40,col,2.5);txt(x+20,bottom+43,label,9,'Helvetica-Bold',col)
y=para(bottom+53,'At most three false positives allowed detection of 35 AI texts with six-feature NERO, 30 each with GPTZero and earlier two-stage NERO, and 12 with original NERO. Thresholds were chosen retrospectively.',9.2,12,True)
sub(y+23,'Combining the responses across letters')
y=para(y+31,'For each letter, we took the median of positive finite entropy-rate estimates across 41 frequency cutoffs and subtracted the original median from the edited median. Four summaries captured the response across letters. We used the mean change for the three lowest original medians, the median change, the mean absolute change and the fraction that increased. We combined these with the two changes described above in a standardized, class-balanced logistic regression with an L2 penalty (C = 0.03), fitted on 10 earlier AI and 27 human texts.')
y=para(y+6,'The model separated all 32 AI texts from the seven controls selected for rewriting. Keeping the three groups in fixed rank order yielded an overall AUC of 0.943. Allowing scores to cross group boundaries raised AUC to 0.960. The unified score is a ranking statistic, without probability calibration.')
sub(y+22,'Evidence at shorter lengths')
y=para(y+30,'In a separate 5,000-character study, a broader response model detected 12 of 50 humanized AI passages versus 4 for the original model, each flagging 16 of 300 controls. AUC rose from 0.726 to 0.764 (paired gain 0.039, 95% interval −0.015 to 0.097). The cohorts and models differed. A new comparison should match length and genre, include contemporary human prose and fix all rules before scoring.')
y=para(y+8,'We estimated the interval for the long-form AUC difference using 20,000 paired bootstrap samples stratified by authorship, with scores held fixed. This excludes uncertainty from model selection.',9,11,True)
print(y);c.save()
