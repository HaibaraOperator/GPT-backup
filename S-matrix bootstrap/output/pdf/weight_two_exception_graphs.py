"""Reproducible weight-two graph atlas and singular-boundary analysis."""
from pathlib import Path
from io import BytesIO
import json
import math
import re
import sympy as s
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from audit_145_disks import basis, diagrams
from check_scalar_zero_mechanisms import faces

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'weight_two_graph_assets'
ASSETS.mkdir(exist_ok=True)
u,v,w = s.symbols('u v w', nonzero=True)
delta = s.symbols('delta', nonzero=True)
x = dict(zip(basis(6),[w-v,v-w,-v,w-v,u,v,w,-w,w]))
X = {edge:s.Symbol('X_{%d%d}' % edge) for edge in basis(6)}
def xx(i,j): return x.get(tuple(sorted((i,j))),s.S.Zero)
def XX(i,j): return X.get(tuple(sorted((i,j))),s.S.Zero)
Q=[]
P=[]
for m,ds,f in diagrams(6):
    if m not in (4,5): continue
    numerator = -(XX(f[0],f[2])+XX(f[1],f[3])) if m==4 else s.Integer(3)
    value=s.factor((numerator/s.prod(X[d] for d in ds)).subs({X[d]:x[d] for d in X}))
    records=Q if m==4 else P
    records.append({'id':('Q' if m==4 else 'P')+str(len(records)+1),
                    'edges':ds,'face':f,'numerator':numerator,'value':value,
                    'formula':numerator/s.prod(X[d] for d in ds)})
R=(v-2*w)/(w*(v-w))
assert len(Q)==21 and len(P)==6
assert s.cancel(sum(z['value'] for z in Q)-6*R)==0
assert s.cancel(sum(z['value'] for z in P)-6*R)==0
def qsum(ids):return s.factor(sum(Q[i-1]['value'] for i in ids))
groups=[([6,18],0),([10,15],0),([12,16],0),([9,11,13,17],-R),
        ([3,5,14],2*R),([1,2,4,7,8,19,20,21],5*R)]
for ids,target in groups: assert s.cancel(qsum(ids)-target)==0
assert s.cancel((12*R).subs(v,w+delta)-(12/w-12/delta))==0

# A Gram check distinguishes analytic kinematics from real Lorentzian scattering.
cyc=lambda i,j:xx((i-1)%6+1,(j-1)%6+1)
G=s.Matrix(6,6,lambda a,b:0 if a==b else
           (cyc(a+1,b+2)+cyc(a+2,b+1)-cyc(a+1,b+1)-cyc(a+2,b+2))/2)
assert G*s.ones(6,1)==s.zeros(6,1)
assert s.factor(G[:3,:3].det())==s.Rational(3,4)*(v-w)**3
assert s.factor(G[2:5,2:5].det())==-s.Rational(3,4)*w**3
assert s.factor(G[:5,:5].subs(v,2*w).det())==u*w**4

# The exact boundary residue has the correct weight-two and weight-four residues.
t=s.symbols('t')
residue=-4*s.pi/t*s.tan(s.pi*t/2)
assert s.series(residue,t,0,4).removeO()==-2*s.pi**2-s.pi**4*t**2/6
(ROOT/'weight_two_exception_checks.json').write_text(json.dumps({
 'Q':[{'id':r['id'],'edges':sorted(r['edges']),'formula':str(r['formula']),'restriction':str(r['value'])} for r in Q],
 'P':[{'id':r['id'],'edges':sorted(r['edges']),'formula':str(r['formula']),'restriction':str(r['value'])} for r in P],
 'Q_sum':str(6*R),'P_sum':str(6*R),
 'residue_I6_in_epsilon':str(residue),
 'real_Lorentzian_slice_possible':False,
 'Gram5_on_v_eq_2w':str(u*w**4)},indent=2))

plt.rcParams.update({'font.family':'DejaVu Sans','mathtext.fontset':'dejavusans',
                     'font.size':11,'axes.unicode_minus':False})
INK='#202733';TEAL='#007E87';RED='#BC354D'
theta={i:math.pi/2-2*math.pi*(i-1)/6 for i in range(1,7)}
vertices={i:np.array([math.cos(theta[i]),math.sin(theta[i])]) for i in theta}

def draw_graph(ax,rec,show_values=True):
    fs=faces(tuple(range(1,7)),rec['edges'])
    centers=[np.mean([vertices[i] for i in f],axis=0) for f in fs]
    for edge in sorted(rec['edges']):
        owners=[j for j,f in enumerate(fs) if all(i in f for i in edge)]
        assert len(owners)==2
        a,b=[centers[j] for j in owners]
        ax.plot([a[0],b[0]],[a[1],b[1]],c=INK,lw=1.7,zorder=1)
        mid=(a+b)/2
        normal=np.array([-(b-a)[1],(b-a)[0]])
        normal=normal/np.linalg.norm(normal)
        label=mid+.105*normal
        ax.text(*label,'$X_{%d%d}$'%edge,ha='center',va='center',fontsize=9,
                bbox={'facecolor':'white','edgecolor':'none','pad':.45},zorder=4)
    for i in range(1,7):
        j=i%6+1
        owner=next(k for k,f in enumerate(fs) if i in f and j in f)
        end=(vertices[i]+vertices[j])/2
        end=end/np.linalg.norm(end)*1.12
        center=centers[owner]
        ax.plot([center[0],end[0]],[center[1],end[1]],c=INK,lw=1.45,zorder=1)
        ax.text(*(end*1.13),str(i),ha='center',va='center',fontsize=10)
    for center,f in zip(centers,fs):
        color=INK if len(f)==3 else TEAL if len(f)==4 else RED
        ax.scatter(*center,s=27 if len(f)==3 else 90,c=color,zorder=5,
                   edgecolors='white',linewidths=.6)
    ax.set_xlim(-1.5,1.5);ax.set_ylim(-1.65,1.6);ax.set_aspect('equal');ax.axis('off')
    ax.text(.02,.98,rec['id'],transform=ax.transAxes,ha='left',va='top',
            fontsize=12,fontweight='bold',color=INK)
    if show_values:
        formula=s.latex(rec['formula'])
        value=s.latex(rec['value'])
        ax.text(.5,-.015,'$'+formula+'$',transform=ax.transAxes,ha='center',va='top',fontsize=11)
        ax.text(.5,-.18,'$= '+value+'$',transform=ax.transAxes,ha='center',va='top',fontsize=11,color=TEAL)

def atlas(records,name,rows,cols=3):
    fig,axs=plt.subplots(rows,cols,figsize=(10,3.5*rows),squeeze=False)
    for ax,rec in zip(axs.flat,records):draw_graph(ax,rec)
    for ax in list(axs.flat)[len(records):]:ax.axis('off')
    fig.subplots_adjust(left=.015,right=.985,bottom=.09,top=.98,wspace=.10,hspace=.48)
    path=ASSETS/(name+'.png');fig.savefig(path,dpi=180,facecolor='white',bbox_inches='tight',pad_inches=.10);plt.close(fig)
    return path

patlas=atlas(P,'pentagon_six_graphs',2)
qatlases=[atlas(Q[a:b],'quartic_graphs_'+str(i+1),3 if b-a>3 else 1)
          for i,(a,b) in enumerate([(0,9),(9,18),(18,21)])]
overview=atlas([Q[0],Q[2],P[0]],'interaction_topologies',1)

styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyNote',fontName='Helvetica',fontSize=10.2,leading=14,
                          spaceAfter=9,textColor=colors.HexColor(INK)))
styles.add(ParagraphStyle(name='SmallNote',parent=styles['BodyNote'],fontSize=8.8,leading=12))
styles.add(ParagraphStyle(name='HeadingNote',fontName='Helvetica-Bold',fontSize=17,leading=21,
                          spaceAfter=14,textColor=colors.HexColor(INK)))
styles.add(ParagraphStyle(name='SubNote',fontName='Helvetica-Bold',fontSize=11.5,leading=15,
                          spaceBefore=8,spaceAfter=7,textColor=colors.HexColor(TEAL)))
story=[]
def para(text,small=False): story.append(Paragraph(text,styles['SmallNote' if small else 'BodyNote']))
def heading(text):story.append(Paragraph(text,styles['HeadingNote']))
def sub(text):story.append(Paragraph(text,styles['SubNote']))
def equation(tex,height=None):
    tex=tex.replace(r'\alpha\prime',r"\alpha'").replace(r'\big|',r'|')
    tex=re.sub(r'\\frac(\d)(\\[A-Za-z]+|[A-Za-z])',r'\\frac{\1}{\2}',tex)
    tex=re.sub(r'\\frac(\d)(?=\{)',r'\\frac{\1}',tex)
    tex=re.sub(r'(\\frac\{[^{}]*\})(\\[A-Za-z]+|[A-Za-z])',r'\1{\2}',tex)
    fig=plt.figure(figsize=(8,.65));fig.patch.set_alpha(0)
    fig.text(.5,.5,'$'+tex+'$',ha='center',va='center',fontsize=14)
    buf=BytesIO();fig.savefig(buf,format='png',dpi=190,bbox_inches='tight',pad_inches=.08);plt.close(fig)
    buf.seek(0);im=Image(buf)
    scale=min(1,510/im.imageWidth)
    im.drawWidth=im.imageWidth*scale;im.drawHeight=im.imageHeight*scale
    # Raster resolution is high; display at approximately 14-point math size.
    natural=72/190
    if im.imageWidth*natural<=510:
        im.drawWidth=im.imageWidth*natural;im.drawHeight=im.imageHeight*natural
    story.extend([im,Spacer(1,8)])
def picture(path,width=510):
    im=Image(str(path));natural_width,natural_height=im.imageWidth,im.imageHeight
    im.drawWidth=width;im.drawHeight=width*natural_height/natural_width
    story.append(im)
def page():story.append(PageBreak())
def footer(canvas,doc):
    canvas.setStrokeColor(colors.HexColor('#BCC6CF'));canvas.line(42,812,553,812)
    canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#566271'))
    canvas.drawString(42,821,'Scalar disk integrals | Exceptional six-point locus | 15 October 2026')
    canvas.drawRightString(553,25,str(doc.page))

heading('Weight two: graphs, regular zeros, and a singular boundary')
para('This companion calculation isolates the order-alpha\' squared coefficient on Z6.6.11. '
     'The graphs below are planar scalar Feynman trees in the local dissection representation, '
     'not separate string worldsheets. All external momenta are massless; all momenta are outgoing.')
equation(r'X_{ij}=(k_i+\cdots+k_{j-1})^2,\qquad Z_6=(\alpha\prime)^3 I_6')
equation(r'Z_6=A_6+\zeta(2)\alpha\prime^2 D_{2,6}+O(\alpha\prime^3),\qquad D_{2,6}=Q_6+P_6')
para('Write delta = v - w. The exceptional locus has the following nine internal channels:')
equation(r'(X_{13},X_{14},X_{15},X_{24},X_{25},X_{26},X_{35},X_{36},X_{46})')
equation(r'=(-\delta,\delta,-v,-\delta,u,v,w,-w,w).')
sub('Rules after removing the common factor zeta(2) alpha\' squared')
equation(r'V_3=1,\quad V_4(p_1p_2p_3p_4)=-(X_{p_1p_3}+X_{p_2p_4}),\quad V_5=3,\quad \Pi_{ij}=1/X_{ij}.')
para('Black dots are cubic vertices; teal dots are four-point vertices; red dots are five-point '
     'vertices. The numbers on external lines label particles. The X labels identify internal '
     'propagators. Each graph is counted once, with the fixed cyclic ordering 1,...,6.')
picture(overview)
para('The two distinct quartic topologies are a quartic endpoint followed by two cubic vertices '
     '(Q1), and a quartic vertex between two cubic vertices (Q3). P1 is a quintic vertex attached '
     'to one cubic vertex. The numerators are the local rules above; the lower lines are their restrictions to L.',True)
para('There is no independent six-point local contact at this order in this representation: '
     'D2,6 has degree -1 in the channel variables. The split into local vertices is a convention; '
     'the complete rational function is the amplitude coefficient.',True)
page()

heading('The six five-point-insertion graphs')
para('There are six cyclic choices for the cubic vertex. Each graph contributes 3/X for the '
     'single exchanged channel; no symmetry factor is added to these color-ordered trees.')
picture(patlas)
equation(r'P_6=3\left(\frac1{X_{13}}+\frac1{X_{15}}+\frac1{X_{24}}+\frac1{X_{26}}+\frac1{X_{35}}+\frac1{X_{46}}\right)')
equation(r'P_6\big|_L=3\left(-\frac1\delta-\frac1v-\frac1\delta+\frac1v+\frac1w+\frac1w\right)')
equation(r'=6\left(\frac1w-\frac1\delta\right)=\frac{6(v-2w)}{w(v-w)}.')
para('Thus the v and -v propagators cancel. Two copies of the -delta channel remain opposite '
     'two copies of the w channel. Their mismatch is precisely the factor v - 2w.')
page()

for idx in range(2):
    heading('Four-point-insertion graphs: '+('Q1-Q9' if idx==0 else 'Q10-Q18'))
    para('Each contribution is -(sum of the two diagonals of the quartic face) divided by its '
         'two internal propagators. The graph displays the propagators; its first formula '
         'displays the numerator, and the second formula is the exact restriction to L.',True)
    picture(qatlases[idx])
    page()

heading('Q19-Q21 and the complete quartic sum')
picture(qatlases[2])
para('Set R = (v - 2w)/[w(v - w)] = 1/w - 1/delta. The following grouping checks all 21 '
     'terms without leaving any implicit cyclic sum:')
data=[['Graph group','Restricted sum'],['Q6 + Q18','0'],['Q10 + Q15','0'],['Q12 + Q16','0'],
      ['Q9 + Q11 + Q13 + Q17','-R'],['Q3 + Q5 + Q14','2R'],
      ['Q1 + Q2 + Q4 + Q7 + Q8 + Q19 + Q20 + Q21','5R']]
tab=Table(data,colWidths=[405,105],rowHeights=25)
tab.setStyle(TableStyle([('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),9),
    ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E7EEF1')),('LINEBELOW',(0,0),(-1,0),.6,colors.gray),
    ('LINEBELOW',(0,-1),(-1,-1),.6,colors.gray),('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
story.extend([tab,Spacer(1,16)])
equation(r'Q_6\big|_L=(-R)+2R+5R=6R,\qquad D_{2,6}\big|_L=12R.')
sub('Why the u dependence disappears')
equation(r'Q_9+Q_{13}=\frac{2w-v}{v\delta},\qquad Q_{11}+Q_{17}=\frac{2w-v}{vw}')
equation(r'Q_9+Q_{11}+Q_{13}+Q_{17}=\frac{2w-v}{v}\left(\frac1\delta+\frac1w\right)=-R.')
para('This is a cancellation among complete diagrams, not a claim that every vertex or '
     'every graph vanishes. At v = 2w, the total Q6 and total P6 vanish separately. Away from '
     'that additional condition they have the same sign as rational functions and add.')
page()

heading('What does regular v = 2w mean physically?')
para('<b>Regularity here means absence of a channel pole in analytically continued kinematic '
     'space.</b> It does not mean that the original real Euler integral converges, or that the '
     'point is accessible to real Lorentzian scattering. With v = 2w and u,w nonzero, all '
     'nine massless propagator channels are nonzero. At finite string scale one must also '
     'avoid x_ij = alpha\' X_ij = 0,-1,-2,..., the pole locations of this scalar disk integral.')
equation(r'v=2w:\qquad (X_{13},X_{14},X_{15},X_{24},X_{25},X_{26},X_{35},X_{36},X_{46})')
equation(r'=(-w,w,-2w,-w,u,2w,w,-w,w).')
para('It is a legitimate analytic tuning of internal invariant masses in complexified '
     'kinematics of sufficiently high dimension. It is not a soft limit and puts no external '
     'leg off shell. For example, alpha\'w = 0.1 and alpha\'u = 0.13 avoid all channel poles.')
sub('A real one-time Lorentzian obstruction')
para('Let s_ij = 2 k_i dot k_j and use mostly-plus signature. On this slice:')
equation(r'(s_{12},s_{23},s_{13})=(-w,-w,3w),\qquad(s_{34},s_{45},s_{35})=(w,w,-3w).')
para('For any three real null momenta in one-time Lorentzian spacetime, the product of their '
     'three pairwise invariants is nonpositive. This follows from '
     's_ij = -2 E_i E_j (1 - n_i dot n_j), allowing either energy sign. The two triples above '
     'have products 3w cubed and -3w cubed, so one is positive whenever w is real and nonzero. '
     '<b>Therefore this regular slice has no real massless Lorentzian realization, in any dimension.</b>')
para('There is a further four-dimensional caveat: the determinant of the Gram matrix of '
     'k1,...,k5 is u w to the fourth power on this slice. It is nonzero for regular u,w. Thus '
     'even complex four-dimensional momenta cannot realize it; complex dimension at least '
     'five suffices. The unrestricted planar kinematic-space audit did not impose 4D Gram constraints.')
sub('The proposed singular limit is an internal factorization limit')
equation(r'v=w+\delta:\quad X_{13}=X_{24}=-\delta,\quad X_{14}=\delta,\quad X_{25}=u,\quad X_{46}=w.')
equation(r'Q_6=P_6=\frac6w-\frac6\delta,\qquad D_{2,6}=\frac{12}w-\frac{12}\delta.')
para('Keep u and w nonzero. At delta = 0, three INTERNAL channels hit their massless poles. '
     'In particular, v = X26 = (k2+k3+k4+k5) squared and w = X46 = (k4+k5) squared '
     'are internal channels, not external virtualities. We nevertheless keep both nonzero '
     'as requested. A pole residue is not a value of the amplitude at the pole.')
page()

heading('Exact string residue at v = w')
para('This calculation does not truncate the string integral. Write epsilon = alpha\' delta, '
     't = alpha\' w, U = alpha\' u, and use dimensionless channels a=x13, b=x14, c=x24, '
     'd=x15, e=x25, f=x26, g=x35, h=x36, i=x46. Hold U,t generic, away from other channel poles.')
equation(r'a=c=-\epsilon,\quad b=\epsilon,\quad d=-t-\epsilon,\quad e=U,\quad f=t+\epsilon,\quad g=i=t,\quad h=-t.')
para('Massless factorization fixes all singular terms near a=b=c=0:')
equation(r'\mathrm{Res}_{a=0} I_6=I_5(b,g,i,d,h),\quad \mathrm{Res}_{c=0} I_6=I_5(b,e,i,d,f)')
equation(r'\mathrm{Res}_{b=0} I_6=B(a,c)B(d,i).')
para('Channels a and c cross, so they have no joint pole. The compatible double poles '
     '(a,b) and (b,c) each have coefficient B(d,i). Write G(t)=Gamma(t)Gamma(-t), and '
     'let F_a,F_c be the constant terms of the first two five-point residues at b=0, '
     'after subtracting B(d,i)/b. On the limiting channels:')
equation(r'F_a=I_5(0,t,t,-t,-t)=G(t)[4\cos(\pi t)-1],\qquad F_c=I_5(0,U,t,-t,t)=-G(t).')
para('The zero first argument here means the regular part just defined, not unrestricted '
     'substitution at a generic pole. Since B(-t-epsilon,t) = -epsilon G(t) + O(epsilon squared), '
     'the compatible double-pole terms contribute 2G(t)/epsilon. The single-pole regular '
     'parts contribute -(F_a+F_c)/epsilon. The remainder of B(a,c) after subtracting 1/a+1/c '
     'is O(epsilon) and gives no additional residue. Therefore:')
equation(r'\mathrm{Res}_{\epsilon=0}I_6=2G-F_a-F_c=4G(t)[1-\cos(\pi t)]=-\frac{4\pi}{t}\tan\frac{\pi t}{2}.')
equation(r'\mathrm{Res}_{\delta=0}Z_6=-\frac{4\pi\alpha\prime}{w}\tan\frac{\pi\alpha\prime w}{2}')
equation(r'=-12\zeta(2)\alpha\prime^2-15\zeta(4)\alpha\prime^4 w^2+O(\alpha\prime^6).')
para('The alpha\' squared coefficient is exactly the graph residue -12. This verifies a '
     'genuine boundary pole of the full string integral. Formal zeros of the tangent at '
     'integer t are not regular exceptions: other channels then hit string poles, and a '
     'separate multivariable limiting prescription is necessary.',True)
page()

heading('Five-point evaluation and the boundary term')
sub('Derivation of the two finite five-point residues')
para('Use the meromorphically continued beta series, with five-point slots ordered as '
     '(X13,X24,X35,X14,X25):')
equation(r'I_5(a,b,c,d,e)=\sum_{n\geq0}\frac{(b+c-e)_n}{n!}B(a+n,b)B(d+n,c).')
para('At the two special five-point limits the n=0 term has B(-t,t)=0, after extracting '
     'the pole as specified on the preceding page. The n>=1 terms give:')
equation(r'F_a=G(t)\left[{}_2F_1(3t,-t;t;1)-1\right]=G(t)\left[\frac{G(t)}{G(2t)}-1\right]')
equation(r'=G(t)[4\cos(\pi t)-1],\qquad F_c=G(t)\left[{}_1F_0(-t;;1)-1\right]=-G(t).')
para('For F_a the series and Gauss summation are first justified for Re(t)<0; for F_c the '
     'binomial sum is first justified for Re(t)>0. Each result is then continued meromorphically. '
     'No common convergence domain on the restricted six-point locus is assumed. Independent '
     'numerical limits using convergent cyclic five-point representations agree with both formulas.')
sub('Yes: the obstruction is a boundary contribution. No: it does not vanish.')
para('After combining the compatible degeneration sectors, the surviving simple pole has '
     'the standard local normal form below, with R(t) = Res I6. This is a model of the '
     'singular part, not a replacement for the full three-dimensional integrand:')
equation(r'I_6^{\mathrm{sing}}=R(t)\int_0^1 q^{\epsilon-1}\,dq=\frac{R(t)}{\epsilon},\qquad \Re\epsilon>0.')
equation(r'R(t)q^{\epsilon-1}=\frac{d}{dq}\left(\frac{R(t)}{\epsilon}q^\epsilon\right).')
para('At nonzero epsilon this is a total derivative with nonzero endpoint difference. '
     'At epsilon=0 its primitive is R(t) log(q), with a logarithmic divergence at the '
     'degeneration q=0. Discarding that endpoint term would discard the factorization pole. '
     'Analytic continuation retains it; it is not a freely chosen zero boundary condition.')
equation(r'\mathrm{Res}_{\delta=0}D_{2,6}=-12,\qquad '
         r'\lim_{\delta\to0}\left(D_{2,6}+\frac{12}{\delta}\right)=\frac{12}{w}.')
para('Even the finite part after minimal subtraction of this weight-two pole is nonzero. '
     'The residue is fixed; finite-part subtractions depend on the coordinate and prescription. '
     'Neither should be confused with a hidden zero of the original disk integral.')
para('Worldsheet collision singularities and massive string poles are allowed and essential. '
     'In a local modulus their expansion is a sum q^(x+N-1), giving 1/(x+N) after integration. '
     'They are ordinary meromorphic factorization poles, not irregular singularities in the '
     'technical differential-equation sense. The present v=w test is the N=0 case.',True)
sub('Sources and scope')
para('C. R. Mafra and O. Schlotterer, Non-abelian Z-theory (2017), section 3.2: '
     '<link href="https://arxiv.org/abs/1609.07078" color="#007E87">arXiv:1609.07078</link>. '
     'N. Arkani-Hamed, C. Figueiredo and G. N. Remmen, Open String Amplitudes (2025), '
     'sections 3 and 5: <link href="https://arxiv.org/abs/2412.20639" color="#007E87">arXiv:2412.20639</link>. '
     'The graph sums, Gram tests and exceptional-locus residue above are calculations for this note. '
     'They concern the scalar diagonal disk integral, not an arbitrary polarized bosonic-string amplitude.',True)

doc=SimpleDocTemplate(str(ROOT/'weight_two_exception_graphs.pdf'),pagesize=(595.28,841.89),
                      rightMargin=42,leftMargin=42,topMargin=46,bottomMargin=42,
                      title='Weight-two graphs and singular boundary of Z6.6.11',
                      author='Research calculation')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print('PASS: 21 quartic and 6 quintic graphs; Q=P=6R; Gram and pole checks passed.')
print(ROOT/'weight_two_exception_graphs.pdf')
