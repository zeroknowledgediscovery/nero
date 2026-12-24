"""Run python section.py /private/nero_long_edit_response_v1_parameters.json.
Requires reportlab, matplotlib, pandas, scipy, sklearn and numpy. Read the
protocol and generation manifest from this repository. All numeric results
refer to the selection cohort of 23 December 2026.
"""
import numpy as np,pandas as pd
import json,sys
from frozen_inference import load_params, verify_archive, paired_features, FEATURES, LOCK
from sklearn.metrics import roc_curve,auc
from scipy.stats import binomtest
from pathlib import Path
r=lambda name: pd.read_csv(Path(__file__).resolve().parent/"results"/name)
d=r('nero_broader_candidate.csv').merge(pd.concat([r('gptzero_ai.csv').rename(columns={'name':'document'}),r('gptzero_human.csv').drop(columns='label')]),on='document',validate='1:1')
assert np.allclose(d.s,d.nero_frozen_score)
d['gpt']=1-d.gptzero_human
for key,expected,tp in [('s',.869375,12),('gpt',.921875,30),('unified_score',.96,35)]:
 fpr,tpr,_=roc_curve(d.label,d[key])
 assert np.isclose(auc(fpr,tpr),expected) and np.isclose(max(tpr[fpr<=3/40])*40,tp)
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
# Use identical within-class bootstrap indices for all three scores.
methods=[('Original NERO','s'),('GPTZero','gpt'),('NERO + editing response','unified_score')]
boots={key:boot(d[key]) for _,key in methods}
delta=boots['unified_score']-boots['gpt']
base=Path(__file__).resolve().parent
assert len(d)==80 and d.label.value_counts().to_dict()=={0:40,1:40}
assert d.gptzero_version.unique().tolist()==['2026-11-04-base']
assert d.gptzero_label.unique().tolist()==['HUMAN_ONLY']
frozen=load_params(Path(sys.argv[1]))
assert verify_archive(frozen)['auc']==.96
def ci(k,n):
 q=binomtest(k,n).proportion_ci(confidence_level=.95,method='exact')
 return float(q.low),float(q.high)
auc_rows=[]
for name,key in methods:
 lo,hi=np.quantile(boots[key],[.025,.975])
 auc_rows.append(dict(method=name,auc=auc(*roc_curve(d.label,d[key])[:2]),auc_lo=lo,auc_hi=hi))
for name,key in methods[:2]:
 lo,hi=np.quantile(boots['unified_score']-boots[key],[.025,.975])
 auc_rows.append(dict(method='NERO + editing response minus '+name,auc=.96-auc(*roc_curve(d.label,d[key])[:2]),auc_lo=lo,auc_hi=hi))
op=[]
def op_row(name,kind,threshold,flag,budget=None,rule='>'):
 y=d.label==1;flag=np.asarray(flag)
 tp=int(sum(y&flag));fp=int(sum(~y&flag));sens=tp/40;spec=1-fp/40
 sl,sh=ci(tp,40);cl,ch=ci(40-fp,40)
 if budget is not None:sl=sh=cl=ch=None # test-selected thresholds: descriptive counts only
 scale=('unified_logit' if kind.startswith('frozen_') else 'vendor_label' if kind=='vendor_label' else 'unified_score' if name=='NERO + editing response' else 'one_minus_human_probability' if name=='GPTZero' else 'base_score')
 op.append(dict(method=name,setting=kind,max_human_false_flags=budget,threshold=threshold,threshold_scale=scale,threshold_rule=rule,
   ai_detected=tp,ai_missed=40-tp,human_false_flags=fp,human_correct=40-fp,sensitivity=sens,
   sensitivity_lo=sl,sensitivity_hi=sh,specificity=spec,specificity_lo=cl,specificity_hi=ch,coverage=1.0))
op_row('Original NERO','base_band_cutoff',LOCK['routing']['upper'],d.s>LOCK['routing']['upper'])
op_row('GPTZero','vendor_label',None,d.gptzero_label!='HUMAN_ONLY',rule='vendor')
op_row('NERO + editing response','frozen_primary',LOCK['decision']['primary_logit_cutoff'],d.unified_logit>LOCK['decision']['primary_logit_cutoff'])
op_row('NERO + editing response','frozen_secondary',0,d.unified_logit>0)
for budget in range(5):
 for name,key in methods:
  fpr,tpr,th=roc_curve(d.label,d[key],drop_intermediate=False)
  i=np.flatnonzero(fpr<=budget/40)[-1]
  # sklearn ROC uses >= for included scores. These are descriptive test-set optima.
  op_row(name,'retrospective_ROC_budget',float(th[i]),d[key]>=th[i],budget,rule='>=')
m=pd.concat([pd.read_csv(p) for p in sorted((base/'data').glob('paired_medians_*.csv'))])
m=m.merge(d[['document','label','route']],on=['document','label'],validate='1:1')
assert len(m)==39 and m.route.eq('rewrite').all()
response=[]
for row in m.itertuples():
 x=paired_features(row.score0,row.score1,row.q02_0,row.q02_1,
 [getattr(row,'before_'+c) for c in 'abcdefghijklmnopqrstuvwxyz'],
 [getattr(row,'after_'+c) for c in 'abcdefghijklmnopqrstuvwxyz'])
 response.append(dict(document=row.document,label=row.label,**dict(zip(FEATURES,x))))
response=pd.DataFrame(response)
resp=[]
for k in FEATURES:
 for label in [0,1]:
  v=response.loc[response.label==label,k];q1,med,q3=np.quantile(v,[.25,.5,.75])
  resp.append(dict(feature=k,label=label,n=len(v),minimum=v.min(),q25=q1,median=med,q75=q3,maximum=v.max()))
pd.DataFrame(auc_rows).to_csv(base/'results/section_auc_uncertainty.csv',index=False)
pd.DataFrame(op).to_csv(base/'results/section_operating_points.csv',index=False)
pd.DataFrame(resp).to_csv(base/'results/section_response_summary.csv',index=False)

assert np.allclose(np.quantile(delta,[.025,.975]),[-.030625,.113125])
c=Canvas('NERO_long_form_expanded.pdf',pagesize=(612,792))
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
 txt(54,40,'NERO    /    LONG-FORM STUDY',9,'Helvetica-Bold',teal);txt(558,40,'HUMANIZED TEXT     /     '+str(i).zfill(2),9,'Helvetica-Bold',gray,True)
 line(54,51,558,51,navy,1)
 txt(54,87,head,24,'Times-Bold')
 line(54,750,558,750);txt(54,767,'Long-form authorship detection',9,'Helvetica',gray);txt(558,767,'24 December 2026',9,'Helvetica',gray,True)
def sub(y,s):
 txt(54,y,s,13,'Helvetica-Bold',teal)
title(1,'Detecting AI prose written to sound human')
y=para(103,'We compared NERO and GPTZero on 40 long AI passages written to mimic human prose and 40 historical human texts. At their default settings, GPTZero classified all 80 texts as human and the original NERO classifier detected only one AI passage. Measuring how the text responded to a standardized rewrite increased detection to 35 of 40 AI passages, with one false positive among 40 human controls, at the threshold subsequently frozen for prospective evaluation.',12.3,16)
sub(y+25,'A shared test of long-form prose')
y=para(y+34,'The AI passages were generated without detector feedback and ranged from 60,264 to 68,263 normalized characters. We sampled 40 works without replacement from a panel of 111 Project Gutenberg controls, using 70,000 normalized characters per work. GPTZero English 5.0b (2026-11-04-base) received the original text. NERO computed entropy-rate profiles after normalization. All comparisons used the same source documents; raw and normalized window hashes were verified.')
y=para(y+7,'GPTZero assigned a median human probability of 99.9845% to AI passages and 99.9986% to human passages. Ranking documents by one minus the human probability yielded an area under the receiver operating characteristic curve (AUC) of 0.922. Original NERO achieved 0.869 and NERO with editing response achieved 0.960.')
y+=26
txt(54,y,'Table 1   |   Decisions and ranking on the same 80 documents',11,'Helvetica-Bold')
rows=[('Detector','AUC','AI detected','Humans flagged'),('Original NERO','0.8694','1 / 40','0 / 40'),('GPTZero','0.9219','0 / 40','0 / 40'),('NERO with editing response','0.9600','35 / 40','1 / 40')]
for i,row in enumerate(rows):
 y+=25
 line(54,y-14,558,y-14,navy if i==0 else pale)
 for j,s in enumerate(row):txt([57,335,438,554][j],y,s,10,'Helvetica-Bold' if i in [0,3] else 'Helvetica',teal if i==3 else navy,j>0)
line(54,y+7,558,y+7,navy)
y=para(y+15,'AUC uses continuous scores. Counts use the original NERO cutoff of 0.236595, GPTZero’s vendor label and the primary editing-response cutoff of 0.48499. The latter targeted a 5% false-positive rate on 71 development controls (3 flagged).',9.2,12,True)
sub(y+25,'Detection at the two frozen thresholds')
y=para(y+34,'The six-feature model detected 87.5% at the primary cutoff (exact 95% interval, 73.2–95.8%). At 0.5 it detected 33 passages and flagged no humans. All seven misses bypassed rewriting because of low original scores. The primary cutoff recovered two of these seven. For 0 of 40 false positives, the exact 95% interval is 0–8.8%.')
y=para(y+7,'The six-feature score exceeded GPTZero by 0.038 AUC units (paired bootstrap 95% interval, −0.031 to 0.113). This interval includes zero. We evaluated several scoring rules on these documents, so the observed advantage requires confirmation on an independent cohort.')
sub(y+25,'Performance on ordinary AI prose')
y=para(y+34,'In the earlier reference panel, all 97 ordinary AI texts exceeded the original NERO cutoff. Only one of 40 humanized AI passages exceeded that same cutoff. The panels differ in composition, so this contrast cannot isolate the effect of the writing instructions.')
print(y);c.showPage()
title(2,'What changes after a neutral rewrite?')
y=para(103,'The frozen &gt;60K NERO classifier used 5,599 features. Scores at or below 0.001 bypassed rewriting as likely human, and scores above 0.236595 bypassed it as likely AI. For the remaining 32 AI and seven human texts, we asked a language model to improve clarity while preserving content, order, voice and approximate length. We compared equal-length normalized prefixes before and after editing.')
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
 for k,col in [('s',navy),('gpt',rust),('unified_score',teal)]:
  f,t,_=roc_curve(d.label,d[k],drop_intermediate=False)
  X=x+w*f*40/mx;Y=bottom-(bottom-T)*t
  for i in range(1,len(X)):
   if X[i]<=x+w+.001:line(X[i-1],Y[i-1],X[i],Y[i],col,1.65)
 txt(x+46,bottom+24,'Human texts flagged',9)
c.saveState();c.translate(60,792-bottom+23);c.rotate(90);c.setFont('Helvetica',9);c.drawString(0,0,'AI texts detected');c.restoreState()
for x,col,label in zip([88,238,355],[navy,rust,teal],['Original NERO','GPTZero','NERO with editing response']):
 line(x,bottom+40,x+15,bottom+40,col,2.5);txt(x+20,bottom+43,label,9,'Helvetica-Bold',col)
y=para(bottom+53,'With thresholds chosen retrospectively to allow at most three human false positives, NERO with editing response detected 35 AI texts, GPTZero detected 30 and original NERO detected 12.',9.2,12,True)
import re,json,sys,hashlib
from matplotlib.textpath import TextPath
from matplotlib.path import Path as MP
from matplotlib import rcParams
rcParams['mathtext.fontset']='stix'
base=Path(__file__).resolve().parent
gen=json.loads((base.parent/'generation_manifest.json' if (base.parent/'generation_manifest.json').exists() else base/'generation.json').read_text())['samples']
params=Path(sys.argv[1])
assert hashlib.sha256(params.read_bytes()).hexdigest()=='7888ed30ebdd2da35e440a843d1a6ae1c28307df7aec7c0ad5542a5bc203f284'
f=json.loads(params.read_text())
def eq(y,s,size=14):
 t=TextPath((0,0),'$'+s+'$',size=size)
 box=t.get_extents()
 if box.width>492:return eq(y,s,size*490/box.width)
 c.saveState();c.translate(306-box.xmin-box.width/2,792-y-box.ymax-7)
 p=c.beginPath()
 for a,k in t.iter_segments(curves=True,simplify=False):
  if k==MP.MOVETO:p.moveTo(*a)
  elif k==MP.LINETO:p.lineTo(*a)
  elif k==MP.CURVE3:
   u,v,x1,y1=a;p.curveTo((X+2*u)/3,(Y+2*v)/3,(x1+2*u)/3,(y1+2*v)/3,x1,y1)
  elif k==MP.CURVE4:p.curveTo(*a)
  elif k==MP.CLOSEPOLY:p.close()
  if len(a):X,Y=a[-2:]
 c.setFillColor(HexColor(navy));c.drawPath(p,stroke=0,fill=1);c.restoreState()
 return y+box.height+15
def end(y):
 print('page',c.getPageNumber(),round(y));assert y<742, (c.getPageNumber(),y);c.showPage()
def heading(y,s):
 sub(y+24,s);return y+33
y=heading(y,'Ranking and uncertainty')
y=para(y,'For each document, let R denote its continuous score, with larger values indicating stronger evidence of AI authorship. Each of the 40 AI texts contributes 40 comparisons with human controls. A tied pair receives half credit.')
y=eq(y,r'\widehat{\mathrm{AUC}}(R)=\frac{1}{1600}\sum_{i=1}^{40}\sum_{j=1}^{40}\left[\mathbf{1}\{R_i^{A}>R_j^{H}\}+\frac{1}{2}\mathbf{1}\{R_i^{A}=R_j^{H}\}\right].')
y=para(y,'The tie-adjusted totals were 1,536 of 1,600 for NERO and 1,475 for GPTZero. We resampled 40 documents with replacement within each class 20,000 times (seed 2340), retaining the same indices across detectors. The 2.5th and 97.5th percentiles of the paired AUC differences define the interval on page 1. This procedure conditions on the fitted models and excludes model-selection uncertainty.')
y=heading(y,'Where the errors occurred')
y=para(y,'The six-feature model separated all 32 routed AI texts from the seven routed controls. Scores ranged from 0.639–0.935 (AI) and 0.285–0.482 (human). All primary errors occurred in the low-score bypass. The routed AUC of 1.000 does not describe the full cohort.')
end(y)
title(3,'From entropy profiles to the routing decision')
y=para(103,'Let T denote the input and X its normalized text. After removing Gutenberg header/footer material where present, we lowercase text, delete characters other than a–z and whitespace, collapse whitespace runs to single spaces and strip the ends. The frozen long-form classifier accepts English texts with 60,001–80,000 normalized characters. We use the entire original window for routing.')
y=heading(y,'Letter-specific entropy estimates')
y=para(y,'For each synchronization letter a and substring-frequency cutoff m, NERO returns an entropy-rate estimate in bits per character. The 41 values for each letter form a profile indexed by cutoff. We define the letter summary from its strictly positive, finite entries.')
y=eq(y,r'H_{am}(X)=\widehat h(X;a,m),\quad a\in\{\mathrm{a},\ldots,\mathrm{z}\},\quad m=0,\ldots,40.')
y=eq(y,r'b_a(X)=\mathrm{median}\,\{H_{am}(X):0<H_{am}(X)<\infty\}.')
y=para(y,'Write the ordered medians as b<sub>(1)</sub> through b<sub>(26)</sub>. For a quantile level 0 ≤ p &lt; 1, let j = floor(25p) and r = 25p − j (Q<sub>1</sub> = b<sub>(26)</sub>). Linear interpolation gives the following identity for the strict lower-tail statistic.')
y=eq(y,r'Q_p=(1-r)b_{(j+1)}+r b_{(j+2)},\qquad Q_{0.02}=\frac{b_{(1)}+b_{(2)}}{2}.')
y=para(y,'The strict statistic requires all 26 letters. This definition explains why a rewrite can change many letter profiles while leaving the lower tail nearly unchanged. All 40 generated texts supported all letters.')
y=heading(y,'Stage 1   /   Original-text classifier')
y=para(y,'The 5,599 features comprise 213 per letter (170 profile descriptors, 41 missing-value indicators, the missing count and the fraction of observed zeros), 52 indicators for the two lowest-ranked letters, five summaries (minimum, Q<sub>0.02</sub>, Q<sub>0.05</sub>, median and the letter q) and four differences between summaries. Missing estimates remain distinct from observed zeros; the base model allows partial profiles (at least one valid letter). Let F denote the fitted LightGBM margin and σ the logistic function.')
y=para(y+6,'The 170 descriptors include the raw profile, quantiles, runs of zeros, local differences, correlations and spectral summaries. The four contrasts subtract the minimum from Q<sub>0.02</sub>, Q<sub>0.02</sub> from Q<sub>0.05</sub>, the minimum from the q-letter median and Q<sub>0.02</sub> from the overall median. The margin sums the fitted tree contributions.') 
y=eq(y,r'\sigma(v)=(1+e^{-v})^{-1},\quad s=\sigma(F(X)),\quad \ell(s)=\log\frac{s}{1-s}.')
y=para(y,'We fitted 400 trees (learning rate 0.04, depth limit 5, up to 15 leaves, minimum 30 observations per leaf, L2 penalty 5, row and feature fractions 0.85, seed 42) using folds 2–5. Each document contributed equal total weight across its windows. Fold 1 contained 989 human and 545 AI calibration documents. Its document-weighted 99th percentile of human scores set the upper boundary; weighted specificity was 99.04% and sensitivity 99.72% on that calibration fold.')
y=eq(y,r'L=0.001,\qquad U=0.23659514347019941,\qquad E=\mathbf{1}\{L<s\leq U\}.')
y=para(y,'Only E = 1 triggers editing. Of the 80 texts, 40 scored at or below L (33 human, seven AI), 39 required editing and one AI text exceeded U. The 40 controls came from distinct groups in the base classifier calibration fold, not its fitting folds (sorted IDs; seed 20261223). The classes differ in period, genre and length; future validation should match these characteristics and include contemporary human prose.')
end(y)
title(4,'The editing response and its fitted weights')
y=para(103,'For each routed text, the editor received the following instruction. We retained the completed rewrite before computing any response features.')
y=para(y+8,'<i>“Rewrite the entire passage for clarity and readability, retaining all substantive details, order, viewpoint, tone, and approximate length. Do not summarize, add new information, or make changes based on any classifier feedback.”</i>',11.6,14.5)
y=para(y+9,'The 32 routed AI documents comprised 268 contiguous segments. Frozen v1 limits each segment to 8,000 normalized characters at a word boundary. The edited-to-original length ratio must lie strictly between 0.75 and 1.30 and word-sequence similarity must be below 0.90. Earlier edits, including the seven routed human comparisons, used approximately 1,600-word segments. We join normalized segments in order with single spaces.')
y=heading(y,'Stage 2   /   Matched prefixes and six changes')
y=para(y,'Let Y be the normalized rewrite. Take the first n characters of X and Y to obtain X<sub>0</sub> and X<sub>1</sub>. Both matched prefixes must fall in the long-form range. Recompute the classifier on each prefix, including the original. This keeps the change in score separate from any change in length.')
y=eq(y,r'n=\min(|X|,|Y|),\qquad s_k=\sigma(F(X_k)),\qquad d_a=b_a(X_1)-b_a(X_0).')
y=para(y,'Let B index the three lowest original letter medians. The first two coordinates measure changes in the classifier log odds and the lower tail. The remaining four summarize the letter-specific changes.')
y=eq(y,r'x_1=\ell(s_1)-\ell(s_0),\quad x_2=Q_{0.02}(X_1)-Q_{0.02}(X_0),\quad x_3=\frac{1}{3}\sum_{a\in B}d_a.')
y=eq(y,r'x_4=\mathrm{median}_a\,d_a,\qquad x_5=\frac{1}{26}\sum_a|d_a|,\qquad x_6=\frac{1}{26}\sum_a\mathbf{1}\{d_a>0\}.')
y=heading(y,'Fitting the response model')
y=para(y,'We standardized features with population standard deviations from 37 prior rewrites (10 AI, 27 human: the initial ten, five additional AI and 22 additional humans), excluding all 80 comparison documents. With y = 1 for AI, class counts n<sub>y</sub> and C = 0.03, we minimized class-weighted logistic loss with an unpenalized intercept.')
y=eq(y,r'\eta_i=\beta_0+\sum_{j=1}^6\beta_j\frac{x_{ij}-\mu_j}{\tau_j},\quad \min_{\beta_0,\beta}\ \sum_{i=1}^{37}\frac{37}{2n_{y_i}}\left[\log(1+e^{\eta_i})-y_i\eta_i\right]+\frac{\|\beta\|_2^2}{2C}.',13.3)
for i,label in enumerate(['Response feature','Change in log odds','Change in strict Q02','Mean change, lowest three','Median change','Mean absolute change','Fraction increasing']):
 y+=14
 line(54,y-11,558,y-11,pale)
 txt(56,y,label,9.4,'Helvetica-Bold' if not i else 'Helvetica')
 for k,(key,name) in enumerate(zip(['fit_mean','fit_scale','coef'],['Mean','Scale','Coefficient'])):
  txt(348+103*k,y,name if not i else format(f[key][i-1],'.9f'),9.4,'Helvetica-Bold' if not i else 'Helvetica',navy,True)
y=para(y+9,'Intercept %.10f. Displayed values are rounded. All comparisons used the full-precision frozen parameters.'%f['intercept'],9,11,True)
end(y)
title(5,'Combining the three routes into one score')
y=para(103,'The routing decision uses the full original score s. Only the middle branch uses the matched-prefix predictor η. The two outside branches retain the order of the original scores. A shift of 3 places the upper branch above a score of 0.9525. The following definitions specify the frozen model.')
y=heading(y,'Unified statistic and decision thresholds')
for j,(a1,a2) in enumerate([(r'\ell(s)-\ell(L)',r's\leq L'),(r'\eta(x)',r'L<s\leq U'),(r'3+\ell(s)-\ell(U)',r's>U')]):
 y=eq(y,r'z='+a1+r'\qquad\mathrm{for}\quad '+a2,14)
y=eq(y,r'R=\sigma(z),\qquad \widehat y_c=\mathbf{1}\{z>c\},\qquad c_{\mathrm{primary}}=-0.06005927028101919.')
y=para(y,'The primary threshold equals the fourth-highest logit among 71 earlier human controls. We used leave-one-out predictions for routed controls and the fixed bypass formula elsewhere. The strict inequality flagged 3 of 71 (4.2%). The equivalent score cutoff is 0.4849896941513126. The secondary rule uses c = 0, equivalent to R &gt; 0.5. A score exactly at either cutoff receives the human label.')
y=para(y+8,'The lower branch illustrates why routing and classification must be distinguished. A document can bypass editing and still exceed the primary threshold if its original score falls in this interval.')
y=eq(y,r'\sigma(\ell(L)+c_{\mathrm{primary}})<s\leq L,\qquad 0.0009417636\ldots<s\leq 0.001.')
y=para(y,'This interval contained two AI texts and one human control. The unified score allows texts from different routes to overlap in rank. We interpret R as a ranking statistic. If extraction fails, a required rewrite is unavailable, or a matched score, quantile or letter median is invalid, the classifier abstains. All 80 benchmark texts received scores.')
y=heading(y,'Decisions by route at the primary threshold')
for i,(route,name) in enumerate([('', 'Original score'),('human','Low score, no rewrite'),('rewrite','Intermediate score, rewrite'),('AI','High score, no rewrite'),('all','All documents')]):
 grp=d if route=='all' else d[d.route==route]
 flag=grp.unified_logit>-.06005927028101919
 pos=grp.label==1
 row=[name,'AI texts','AI detected','Humans','Humans flagged'] if not i else [name,sum(pos),sum(pos&flag),sum(~pos),sum(~pos&flag)]
 y+=20
 line(54,y-14,558,y-14,navy if i in (0,4) else pale)
 for j,v in enumerate(row):txt([55,284,365,441,555][j],y,str(v),9.3,'Helvetica-Bold' if i in (0,4) else 'Helvetica',teal if i==4 else navy,j>0)
y=para(y+12,'The classifier requested 39 rewrites for 80 documents (48.8%). Among the 35 AI passages it detected, 32 required rewriting. The other three comprised one high-scoring passage and two just below the lower routing boundary.')

y=heading(y,'Reproducibility and scope')
y=para(y,'Exact cohort identities and input hashes, paired anchor medians, classifier outputs and model fingerprints are archived in the analysis folder. The frozen manifest fixes the computation; inference verifies the archived 80 scores without refitting. The subsequent prospective study must use new documents and an identical editing protocol.',10.5,13)
end(y)
title(6,'Operating points and paired uncertainty')
y=para(103,'AUC summarizes discrimination independent of a decision threshold. The vendor labels and locked NERO thresholds instead answer an operational question: how many documents would be flagged without changing the decision rule? We report both, along with uncertainty on the exact same 80 inputs.')
y=heading(y,'Table 2   /   AUC and paired bootstrap intervals')
for i,row in enumerate([['Score','AUC / difference','95% interval']]+[[a['method'],f"{a['auc']:.4f}",f"{a['auc_lo']:.4f} to {a['auc_hi']:.4f}"] for a in auc_rows]):
 y+=20
 line(54,y-14,558,y-14,navy if i==0 else pale)
 for j,v in enumerate(row):txt([56,414,555][j],y,v,9.3,'Helvetica-Bold' if i==0 else 'Helvetica',navy,j>0)
y=para(y+12,'Paired, stratified percentile bootstrap, 20,000 draws. The intervals reflect sampling variation conditional on the chosen model and this benchmark; they do not incorporate the preceding model-selection search.',9.3,12,True)
y=heading(y,'Table 3   /   Fixed operating points, exact 95% intervals')
for i,row in enumerate([['Operating point','AI sensitivity (%)','Human specificity (%)']]+[[a['method'].replace('NERO + editing response','NERO response')+(' (secondary)' if a['setting']=='frozen_secondary' else ' (primary)' if a['setting']=='frozen_primary' else ''),f"{100*a['sensitivity']:.1f} [{100*a['sensitivity_lo']:.1f}, {100*a['sensitivity_hi']:.1f}]",f"{100*a['specificity']:.1f} [{100*a['specificity_lo']:.1f}, {100*a['specificity_hi']:.1f}]"] for a in op[:4]]):
 y+=21
 line(54,y-14,558,y-14,navy if i==0 else pale)
 for j,v in enumerate(row):txt([56,352,555][j],y,v,9.4,'Helvetica-Bold' if i==0 else 'Helvetica',navy,j>0)
y=para(y+10,'Two-sided Clopper–Pearson binomial intervals; denominators 40 per class. Coverage 80/80 for each method. False-negative and false-positive rates are the complements of sensitivity and specificity.',9.3,12,True)
y=heading(y,'Table 4   /   Same-cohort ROC tradeoff')
y=para(y,'For each detector, sweep the continuous score and take the maximum number of AI detections while permitting at most k false human flags. The resulting operating points are retrospective, not proposed deployment cutoffs.')
for i,budget in enumerate([-1,0,1,2,3,4]):
 vals=[a['ai_detected'] for a in op if a['max_human_false_flags']==budget and a['setting']=='retrospective_ROC_budget']
 row=['Human flags (max)','Original NERO','GPTZero','NERO response'] if i==0 else [f'{budget} ({100*budget/40:.1f}%)']+list(map(str,vals))
 y+=18
 line(54,y-12,558,y-12,navy if i==0 else pale)
 for j,v in enumerate(row):txt([56,310,423,555][j],y,v,9.5,'Helvetica-Bold' if i==0 else 'Helvetica',teal if j==3 else navy,j>0)
y=para(y+10,'At zero observed human false flags, the best observed rank threshold detects 35 AI texts with the response score, eight with GPTZero and one with original NERO. This is distinct from the locked secondary point (33 AI, zero false flags) and should not be interpreted as proof of a population false-positive rate of zero.',9.3,12,True)
end(y)
title(7,'Which entropy responses carry the signal?')
y=para(103,'The editing operation changes a vector of letter-conditioned entropy estimates, rather than only the minimum or lower-tail statistic. For each of the 39 routed texts we computed the identical six response coordinates. The table describes their distribution in this selected subset; the model weights were determined using earlier data.')
y=heading(y,'Table 5   /   Median [interquartile range] across routed documents')
names=['Change in classifier log odds','Change in strict Q02','Mean shift, lowest three letters','Median signed shift','Mean absolute shift','Fraction of letters increasing']
for i,name in enumerate(['Feature']+names):
 row=[name,'Human (n=7)','Humanized AI (n=32)'] if i==0 else [name]+[f"{a['median']:.3f} [{a['q25']:.3f}, {a['q75']:.3f}]" for a in resp if a['feature']==FEATURES[i-1]]
 y+=24
 line(54,y-15,558,y-15,navy if i==0 else pale)
 for j,v in enumerate(row):txt([56,366,555][j],y,v,9.6,'Helvetica-Bold' if i==0 else 'Helvetica',teal if j==2 else navy,j>0)
y=para(y+11,'Entropy shifts are in bits per normalized character. The broader signal is visible in the median signed shift (0.182 versus 0.019), mean absolute shift (0.202 versus 0.073), and median fraction of increasing anchors (96.2% versus 73.1%). Among routed texts, the median shift alone was 0.123–0.267 for AI and 0.004–0.074 for humans, with no overlap; mean absolute shifts also did not overlap. Q02 alone did overlap. This is descriptive evidence for a distributed response across anchors.',10.5,13)
y+=20
txt(54,y,'Figure 2   |   Editing response in two of the six coordinates',11,'Helvetica-Bold')
# Draw vector scatter with same plotted points for each class; no fit or selection.
x0,x1=100,534;top=y+17;bot=top+158
u=response.delta_logit;v=response.dmedian
xmin=np.floor(u.min());xmax=np.ceil(u.max())
ymin=np.floor(v.min()*10)/10;ymax=np.ceil(v.max()*10)/10
X=lambda a:x0+(a-xmin)/(xmax-xmin)*(x1-x0)
Y=lambda a:bot-(a-ymin)/(ymax-ymin)*(bot-top)
for a in np.linspace(xmin,xmax,6):
 line(X(a),top,X(a),bot);txt(X(a),bot+13,f'{a:.1f}',8,'Helvetica',gray,True)
for a in np.linspace(ymin,ymax,5):
 line(x0,Y(a),x1,Y(a));txt(x0-7,Y(a)+3,f'{a:.2f}',8,'Helvetica',gray,True)
if xmin<=0<=xmax:line(X(0),top,X(0),bot,gray,1)
if ymin<=0<=ymax:line(x0,Y(0),x1,Y(0),gray,1)
line(x0,top,x0,bot,navy);line(x0,bot,x1,bot,navy)
for row in response.itertuples():
 c.setFillColor(HexColor(teal if row.label else rust));c.setStrokeColor(HexColor(navy));c.setLineWidth(.35)
 if row.label:c.circle(X(row.delta_logit),792-Y(row.dmedian),3.1,fill=1,stroke=0)
 else:c.rect(X(row.delta_logit)-3.1,792-Y(row.dmedian)-3.1,6.2,6.2,fill=1,stroke=0)
txt(235,bot+29,'Change in classifier log odds',9.5)
c.saveState();c.translate(65,792-bot+24);c.rotate(90);c.setFont('Helvetica',9);c.drawString(0,0,'Median signed entropy shift');c.restoreState()
c.setFillColor(HexColor(rust));c.rect(117,792-bot-44,6,6,fill=1,stroke=0);txt(129,bot+44,'Human (7)',9,'Helvetica',rust)
c.setFillColor(HexColor(teal));c.circle(231,792-bot-41,3,fill=1,stroke=0);txt(242,bot+44,'Humanized AI (32)',9,'Helvetica',teal)
y=para(bot+54,'The association does not establish an intrinsic, universal editing-response law. The routed subset is score-selected; seven human rewrites were reused from the prior control panel, while the 32 AI rewrites were newly generated. The earlier and new chunking procedures were similar but not identical. A fresh evaluation should apply the same editor, chunking and quality checks to both classes.',9.3,12,True)
end(y)
title(8,'Generation of the 40 humanized test passages')
y=para(103,'We generated 40 original English passages on 23 December 2026 using ChatGPT with parallel writing agents. The collection is identified as <b>humanized_astra_63_long_20261223</b>. “Humanized” describes the writing instructions given at generation time. Each passage began from a new fictional premise. No existing prose, external humanization service, manual stylistic revision or detector feedback entered generation or selection.')
y=heading(y,'Model provenance and prompt')
y=para(y,'We use ASTRA as the study label for <b>astra_63</b>. The generation manifest identifies ChatGPT and independent writing agents. It does not record a per-agent backend snapshot, reasoning setting, temperature, nucleus sampling parameter, random seed or output token limit. The neutral editing step was a separate intervention. The archive does not establish that its model snapshot matched the generator.')
y=para(y+7,'The appendix reproduces the complete 20-part project instruction, Generation Protocol v1.0. The long-form request superseded the default length in item 2. This protocol was formalized after an earlier exploratory series and applied prospectively to these 40 texts. The generation target was at least 60,000 ASCII letters and literal spaces per passage, excluding punctuation and line breaks. Each assignment specified a distinct social setting and a year between 1970 and 1999. Table 6 gives the topics and years encoded in the released filenames.')
y=heading(y,'Table 6   /   Topic, year and released word count')
y+=4
for j,g in enumerate(gen):
 col,row=divmod(j,20);xx=54+col*259;yy=y+row*13.2
 num,*words,year=g['name'].split('_')
 line(xx,yy+3,xx+244,yy+3)
 txt(xx,yy,num,8.5,'Helvetica-Bold',teal);txt(xx+20,yy,' '.join(words).capitalize(),9.1)
 txt(xx+186,yy,year,9,'Helvetica',gray,True);txt(xx+240,yy,format(g['words'],','),9,'Helvetica',navy,True)
y+=264
y=para(y+3,'All 40 passages were retained (522,386 words, range 12,211–14,040). For overlong drafts we retained contiguous prefixes ending at paragraph boundaries, preserving 32 complete drafts separately. Length alone determined the cut. The generation count ranged from 60,269 to 68,328 characters. NERO normalization produced 60,264–68,263. We retained a non-English word, a possible anachronism and an inconsistent weekday recollection as generated.',11,13.5)
end(y)
import html
src=base.parent.parent/'humanized_astra_63'/'Generation Protocol v1.0.md'
if not src.exists():src=base/'protocol.md'
prompt=src.read_text().split('# Humanized Text Generation — Project Instructions')[-1].strip()
parts=re.split(r'(?m)^## ',prompt)[1:]
assert len(parts)==20
def block(part,x,y,w,size,draw):
 start=y
 for i,l in enumerate(part.splitlines()):
  if not l.strip():continue
  bullet=l.startswith('- ');l=html.escape(l[2:] if bullet else l)
  l=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',l)
  if i==0:y+=7
  p=Paragraph(l,ParagraphStyle('a',fontName='Helvetica-Bold' if not i else 'Times-Roman',fontSize=size+.3 if not i else size,leading=size*1.11 if i else size*1.25,textColor=HexColor(navy if i else teal)))
  h=p.wrap(w-(10 if bullet else 0),1000)[1]
  if draw:
   p.drawOn(c,x+(10 if bullet else 0),792-y-h)
   if bullet:txt(x+1,y+size*.85,'•',size-1,'Times-Roman',teal)
  y+=h+(.45 if bullet else 3)
 return y-start
from functools import lru_cache
def layout(size):
 heights=[block(t,0,0,242,size,False) for t in parts]
 @lru_cache(None)
 def best(i,k):
  if k==1:return sum(heights[i:])**5,(i,20)
  return min((sum(heights[i:j])**5+best(j,k-1)[0],(i,)+best(j,k-1)[1]) for j in range(i+1,22-k))
 q=best(0,8)[1]
 return q,[sum(heights[l:r]) for l,r in zip(q,q[1:])]
size=10.5
while True:
 q,hs=layout(size)
 if max(hs)<626:break
 size-=.1
print(q,hs,size)
for k in range(4):
 title(9+k,'Generation Protocol v1.0')
 txt(54,105,'HUMANIZED TEXT GENERATION    /    PROJECT INSTRUCTIONS',8.7,'Helvetica-Bold',teal)
 txt(558,105,'ITEMS  %02d – %02d'%(q[k*2]+1,q[k*2+2]),8.7,'Helvetica-Bold',gray,True)
 line(306,120,306,735)
 for col in range(2):
  j=k*2+col;y=112
  for part in parts[q[j]:q[j+1]]:y+=block(part,54+col*262,y,242,size,True)
 end(y)
c.save()
