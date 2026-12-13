"""Fresh geometric illustrations for Wilson–Landis Figs. 1 and 10; no solid-law test."""
from pathlib import Path
import hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def determinant(nodes,xi,eta):
    dxi=np.array([-(1-eta),1-eta,1+eta,-(1+eta)])/4
    deta=np.array([-(1-xi),-(1+xi),1+xi,1-xi])/4
    return np.linalg.det(nodes.T@np.column_stack([dxi,deta]))


def main():
    output=Path('build/reference-model/wilson-landis');output.mkdir(parents=True,exist_ok=True)
    X=np.r_[np.linspace(-5,-1e-6,501),np.linspace(1e-6,5,501)];opening=1.4;h=.7
    u_jump=opening/2*np.sign(X);u_ramp=opening*np.clip(X/h,-.5,.5)
    fields=[1-np.exp(-abs(X)/2),1-np.exp(-np.maximum(abs(X)-h/2,0)/2)]
    fig,axes=plt.subplots(2,2,figsize=(9,6),layout='constrained')
    for col,(u,intact,descriptor) in enumerate(zip((u_jump,u_ramp),fields,('Analytic displacement jump','Continuous displacement ramp'))):
        axes[0,col].plot(X,intact,label='Before opening');axes[0,col].plot(X+u,intact,'--',label='After opening');axes[0,col].set(xlabel='Current normal coordinate / $\\ell_0$',ylabel='Intactness $1-d$',title=f'Figure 1({chr(97+col)}): {descriptor}');axes[0,col].legend(fontsize=8)
        axes[1,col].plot(X,u,color='tab:blue');axes[1,col].set(xlabel='Reference normal coordinate / $\\ell_0$',ylabel='Normal displacement / $\\ell_0$',title=f'Figure 1({chr(99+col)}): displacement');axes[1,col].axhline(0,color='.8',lw=.5)
    fig.suptitle('Wilson–Landis Figure 1: crack opening and discretization geometry')
    fig.supxlabel('Geometric illustration, not a constitutive verification. A linear ramp is contained in the active continuous quadratic displacement space.',fontsize=8)
    path1=output/'figure-01-labeled.pdf';fig.savefig(path1);plt.close(fig)

    square=np.array([[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]])
    angle=np.pi/4;rotation=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
    fig,axes=plt.subplots(1,2,figsize=(9,4.5),layout='constrained');records=[]
    for axis,reference,panel,description in zip(axes,(square,square@rotation.T),('a','b'),('aligned cell','oblique cell')):
        current=reference.copy();current[reference[:,1]>1e-12,1]+=.6
        corner=np.array([determinant(current,x,y)/determinant(reference,x,y) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))])
        center=determinant(current,0,0)/determinant(reference,0,0)
        assert abs(center-np.mean(corner))<1e-14
        for nodes,style,label in ((reference,'-','Reference'),(current,'--','Opened')):
            curve=nodes[[0,1,2,3,0]];axis.plot(curve[:,0],curve[:,1],style,marker='o',label=label)
        axis.axhline(0,color='tab:red',lw=.8,label='Crack direction');axis.set(aspect='equal',xlabel='Tangential coordinate',ylabel='Normal coordinate',title=f'Figure 10({panel}): {description}');axis.legend(fontsize=8)
        axis.text(.03,.03,f'$J_{{min}}={corner.min():.3f}$; $J_{{max}}={corner.max():.3f}$',transform=axis.transAxes)
        records.append({'orientation':description,'corner_J':corner.tolist(),'center_J':center,'reference_Q1_AppB_stretch':.7*center+.3*corner.max()})
    fig.suptitle('Wilson–Landis Figure 10: reference Q1 element geometry')
    fig.supxlabel('Illustration of the published element-aperture construction. New solid simulations retain quadratic displacement and the sole finite constitutive law.',fontsize=8)
    path10=output/'figure-10-labeled.pdf';fig.savefig(path10);plt.close(fig)
    receipt={'scope':'geometric constructions corresponding to published illustrations, not validation of another solid material','figure1':{'opening':opening,'reference_band':h,'current_band':h+opening},'figure10':records,'artifacts':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (path1,path10)}}
    Path('validation/evidence/reference-model/geometric-illustrations.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('Wrote labeled geometric Figures 1 and 10.')

if __name__=='__main__':main()
