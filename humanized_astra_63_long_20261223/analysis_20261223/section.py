"""Run python section.py /private/nero_long_edit_response_v1_parameters.json.
Requires reportlab, matplotlib, pandas, scipy, sklearn and numpy. Read the
protocol and generation manifest from this repository. All numeric results
refer to the selection cohort of 23 December 2026.
"""
import numpy as np,pandas as pd
from sklearn.metrics import roc_curve,auc
from scipy.stats import binomtest
from pathlib import Path
r=lambda name: pd.read_csv(Path(__file__).resolve().parent/"results"/name)
d=r('nero_broader_candidate.csv').merge(pd.concat([r('gptzero_ai.csv').rename(columns={'name':'document'}),r('gptzero_human.csv').drop(columns='label')]),on='document',validate='1:1')
assert np.allclose(d.s,d.nero_frozen_score)
d['gpt']=1-d.gptzero_human
d['old']=np.where(d.route=='rewrite',1+d.p,np.where(d.s>.23659514347019941,2+d.s,d.s))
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
c=Canvas('NERO_long_form_methods.pdf',pagesize=(612,792))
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
y=para(y+34,'The AI passages were generated without detector feedback and ranged from 60,264 to 68,263 normalized characters. We sampled 40 works without replacement from a panel of 111 Project Gutenberg controls, using 70,000 normalized characters per work. GPTZero English 5.0b (2026-11-04-base) received the original text. NERO computed entropy-rate profiles after normalization. All comparisons used the same documents.')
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
y=para(y+34,'The six-feature model detected 87.5% at the primary cutoff (exact 95% interval, 73.2–95.8%). At 0.5 it detected 33 passages and flagged no humans. All seven misses bypassed rewriting because of low original scores. The primary cutoff recovered two of these seven. For 0 of 40 false positives, the exact 95% interval is 0–8.8%.')
y=para(y+7,'The six-feature score exceeded GPTZero by 0.038 AUC units (paired bootstrap 95% interval, −0.031 to 0.113). This interval includes zero. We evaluated several scoring rules on these documents, so the observed advantage requires confirmation on an independent cohort.')
y=para(y+6,'All 97 ordinary AI texts exceeded the original cutoff in an earlier panel. The earlier two-stage rule flagged 12 of 111 controls, of which 40 were sampled here.',10.8,13)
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
 print('page',c.getPageNumber(),round(y));c.showPage()
def heading(y,s):
 sub(y+24,s);return y+33
y=heading(y,'Ranking and uncertainty')
y=para(y,'For each document, let R denote its continuous score, with larger values indicating stronger evidence of AI authorship. Each of the 40 AI texts contributes 40 comparisons with human controls. A tied pair receives half credit.')
y=eq(y,r'\widehat{\mathrm{AUC}}(R)=\frac{1}{1600}\sum_{i=1}^{40}\sum_{j=1}^{40}\left[\mathbf{1}\{R_i^{A}>R_j^{H}\}+\frac{1}{2}\mathbf{1}\{R_i^{A}=R_j^{H}\}\right].')
y=para(y,'The frozen score ordered 1,536 of 1,600 pairs correctly, compared with 1,475 for GPTZero. We resampled 40 documents with replacement within each class 20,000 times (seed 2340), retaining the same indices across detectors. The 2.5th and 97.5th percentiles of the paired AUC differences define the interval on page 1. This procedure conditions on the fitted models and excludes model-selection uncertainty.')
y=heading(y,'Where the errors occurred')
y=para(y,'The six-feature model separated all 32 routed AI texts from the seven routed controls. Their scores ranged from 0.639 to 0.935 and 0.285 to 0.482, respectively. At the primary cutoff, all five false negatives and the single false positive came from the low-score group that bypassed editing. The conditional AUC of 1.000 therefore overstates performance across the full cohort.')
end(y)
title(3,'From entropy profiles to the routing decision')
y=para(103,'Let T denote the input and X its normalized text. We lowercase the text, delete characters other than a–z and whitespace, collapse whitespace runs to single spaces and strip the ends. The frozen long-form classifier accepts English texts with 60,001–80,000 normalized characters. We use the entire original window for routing.')
y=heading(y,'Letter-specific entropy estimates')
y=para(y,'For each synchronization letter a and substring-frequency cutoff m, NERO returns an entropy-rate estimate in bits per character. The 41 values for each letter form a profile indexed by cutoff. We define the letter summary from its strictly positive, finite entries.')
y=eq(y,r'H_{am}(X)=\widehat h(X;a,m),\quad a\in\{\mathrm{a},\ldots,\mathrm{z}\},\quad m=0,\ldots,40.')
y=eq(y,r'b_a(X)=\mathrm{median}\,\{H_{am}(X):0<H_{am}(X)<\infty\}.')
y=para(y,'Write the ordered medians as b<sub>(1)</sub> through b<sub>(26)</sub>. For a quantile level p, let j = floor(25p) and r = 25p − j. Linear interpolation gives the following identity for the strict lower-tail statistic.')
y=eq(y,r'Q_p=(1-r)b_{(j+1)}+r b_{(j+2)},\qquad Q_{0.02}=\frac{b_{(1)}+b_{(2)}}{2}.')
y=para(y,'The strict statistic requires all 26 letters. This definition explains why a rewrite can change many letter profiles while leaving the lower tail nearly unchanged. All 40 generated texts supported all letters.')
y=heading(y,'Stage 1   /   Original-text classifier')
y=para(y,'The 5,599 features comprise 213 per letter (170 profile descriptors, 41 missing-value indicators, the missing count and the fraction of observed zeros), 52 indicators for the two lowest-ranked letters, five summaries (minimum, Q<sub>0.02</sub>, Q<sub>0.05</sub>, median and the letter q) and four differences between summaries. Missing estimates remain distinct from observed zeros. Let F denote the fitted LightGBM margin and σ the logistic function.')
y=para(y+6,'The 170 descriptors include the raw profile, quantiles, runs of zeros, local differences, correlations and spectral summaries. The four contrasts subtract the minimum from Q<sub>0.02</sub>, Q<sub>0.02</sub> from Q<sub>0.05</sub>, the minimum from the q-letter median and Q<sub>0.02</sub> from the overall median. The margin sums the fitted tree contributions.') 
y=eq(y,r'\sigma(v)=(1+e^{-v})^{-1},\quad s=\sigma(F(X)),\quad \ell(s)=\log\frac{s}{1-s}.')
y=para(y,'We fitted 400 trees (learning rate 0.04, depth limit 5, up to 15 leaves, minimum 30 observations per leaf, L2 penalty 5, row and feature fractions 0.85, seed 42) using folds 2–5. Each document contributed equal total weight across its windows. Fold 1 contained 989 human and 545 AI calibration documents. Its weighted 99th percentile for human scores set the upper boundary.')
y=eq(y,r'L=0.001,\qquad U=0.23659514347019941,\qquad E=\mathbf{1}\{L<s\leq U\}.')
y=para(y,'Only E = 1 triggers editing. Of the 80 texts, 40 scored at or below L (33 human, seven AI), 39 required editing and one AI text exceeded U. We sampled controls from distinct groups in the calibration fold, using sorted identifiers and seed 20261223. The human and AI texts also differ in period, genre and length. Independent validation should match these characteristics and include contemporary human prose.')
end(y)
title(4,'The editing response and its fitted weights')
y=para(103,'For each routed text, the editor received the following instruction. We retained the completed rewrite before computing any response features.')
y=para(y+8,'<i>“Rewrite the entire passage for clarity and readability, retaining all substantive details, order, viewpoint, tone, and approximate length. Do not summarize, add new information, or make changes based on any classifier feedback.”</i>',11.6,14.5)
y=para(y+9,'The 32 routed AI documents comprised 268 contiguous segments. Frozen v1 limits each segment to 8,000 normalized characters at a word boundary. The edited-to-original length ratio must lie strictly between 0.75 and 1.30 and word-sequence similarity must be below 0.90. Earlier development edits sometimes used approximately 1,600 words per segment. We join normalized segments in order with single spaces.')
y=heading(y,'Stage 2   /   Matched prefixes and six changes')
y=para(y,'Let Y be the normalized rewrite. Take the first n characters of X and Y to obtain X<sub>0</sub> and X<sub>1</sub>. Both matched prefixes must fall in the long-form range. Recompute the classifier on each prefix, including the original. This keeps the change in score separate from any change in length.')
y=eq(y,r'n=\min(|X|,|Y|),\qquad s_k=\sigma(F(X_k)),\qquad d_a=b_a(X_1)-b_a(X_0).')
y=para(y,'Let B index the three lowest original letter medians. The first two coordinates measure changes in the classifier log odds and the lower tail. The remaining four summarize the letter-specific changes.')
y=eq(y,r'x_1=\ell(s_1)-\ell(s_0),\quad x_2=Q_{0.02}(X_1)-Q_{0.02}(X_0),\quad x_3=\frac{1}{3}\sum_{a\in B}d_a.')
y=eq(y,r'x_4=\mathrm{median}_a\,d_a,\qquad x_5=\frac{1}{26}\sum_a|d_a|,\qquad x_6=\frac{1}{26}\sum_a\mathbf{1}\{d_a>0\}.')
y=heading(y,'Fitting the response model')
y=para(y,'We standardized features using population standard deviations from 37 earlier rewrites (10 AI, 27 human). All 80 comparison texts were excluded from this fit. With y = 1 for AI, class counts n<sub>y</sub> and C = 0.03, we minimized the class-weighted logistic loss with an unpenalized intercept.')
y=eq(y,r'\eta_i=\beta_0+\sum_{j=1}^6\beta_j\frac{x_{ij}-\mu_j}{\tau_j},\quad \min_{\beta_0,\beta}\ \sum_{i=1}^{37}\frac{37}{2n_{y_i}}\left[\log(1+e^{\eta_i})-y_i\eta_i\right]+\frac{\|\beta\|_2^2}{2C}.',13.3)
for i,label in enumerate(['Response feature','Change in log odds','Change in strict Q02','Mean change, lowest three','Median change','Mean absolute change','Fraction increasing']):
 y+=16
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
y=para(y,'This interval contained two AI texts and one human control. The unified score permits reordering between groups, raising AUC from 0.9425 under fixed group ordering to 0.9600. We interpret R as a ranking statistic. If extraction fails, a required rewrite is unavailable, or a matched score, quantile or letter median is invalid, the classifier abstains. All 80 benchmark texts received scores.')
y=heading(y,'Earlier three-feature classifier')
y=para(y,'The earlier model used the same gates. We reconstructed its logistic regression from five prior AI and five prior human rewrites, using the same loss with C = 1, equal weights and three standardized inputs. In the coordinate order shown below, the fitted intercept was 0.00195988.')
y=eq(y,r'u=(\ell(s_0),x_1,x_2),\qquad p=\sigma\left(\alpha_0+\sum_{j=1}^3\alpha_j(u_j-m_j)/t_j\right).')
y=eq(y,r'm=(-5.96273388,-0.20678287,0.09424004),\quad t=(0.43350985,1.44729455,0.15467925).',12)
y=eq(y,r'\alpha=(0.32436185,1.11907219,0.78737102),\quad R_{\mathrm{old}}=s\ (s\leq L),\ \ 1+p\ (E=1),\ \ 2+s\ (s>U).',12)
y=para(y,'The earlier rule labeled upper bypasses AI and lower bypasses human. For routed texts it required p &gt; 0.4459787620160679. It detected 27 of the 32 routed AI texts plus the upper bypass. The reconstructed probabilities agreed with the archived predictions to within 0.000001.')
end(y)
title(6,'Generation of the 40 humanized test passages')
y=para(103,'We generated 40 original English passages on 23 December 2026 using ChatGPT with parallel writing agents. The collection is identified as <b>humanized_astra_63_long_20261223</b>. “Humanized” describes the writing instructions given at generation time. Each passage began from a new fictional premise. No existing prose, external humanization service, manual stylistic revision or detector feedback entered generation or selection.')
y=heading(y,'Model provenance and prompt')
y=para(y,'We use ASTRA as the study label for <b>astra_63</b>. The generation manifest identifies ChatGPT and independent writing agents. It does not record a per-agent backend snapshot, reasoning setting, temperature, nucleus sampling parameter, random seed or output token limit. The neutral editing step was a separate intervention. The archive does not establish that its model snapshot matched the generator.')
y=para(y+7,'The appendix reproduces the complete 20-part project instruction, Generation Protocol v1.0. The long-form request superseded the default length in item 2. This protocol was formalized after an earlier exploratory series and applied prospectively to these 40 texts. The generation target was at least 60,000 ASCII letters and literal spaces per passage, excluding punctuation and line breaks. Each assignment specified a distinct social setting and a year between 1970 and 1999. Table 2 gives the topics and years encoded in the released filenames.')
y=heading(y,'Table 2   /   Topic, year and released word count')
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
 title(7+k,'Generation Protocol v1.0')
 txt(54,105,'HUMANIZED TEXT GENERATION    /    PROJECT INSTRUCTIONS',8.7,'Helvetica-Bold',teal)
 txt(558,105,'ITEMS  %02d – %02d'%(q[k*2]+1,q[k*2+2]),8.7,'Helvetica-Bold',gray,True)
 line(306,120,306,735)
 for col in range(2):
  j=k*2+col;y=112
  for part in parts[q[j]:q[j+1]]:y+=block(part,54+col*262,y,242,size,True)
 end(y)
c.save()
