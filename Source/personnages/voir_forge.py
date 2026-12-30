import sys; from perso import *; from planche import vue; from geste_forge import *; from PIL import Image
b=Perso('bran_rig'); src=Perso('habitants/tavernier'); base=b.recible(src,'breathing_idle'); g=geste(b,base); print('manque',g['manque'])
P,Q=b.fk(g['L'],g['h']); R=[]
for a in (0,-70,60):
    r=[]
    for t in (.05,.35,.6,.75,.85,1.0,6.5):
        i=round(t*30); V=b.peau(P[i],Q[i]); pts=[V]; col=[np.full((len(V),3),.7)*(0.4+.6*((V[:,[2]]-V[:,2].min())/np.ptp(V[:,2])))]
        e=b.k['RightHand']; r_=qmul(Q[i,e],qinv(b.rq[e])); c=P[i,e]+qrot(Q[i,e],g['acc']['Right']['centre']); u=qrot(r_,g['acc']['Right']['rep'][:,0]); w=qrot(r_,g['acc']['Right']['rep'][:,1]); q=np.linspace(-.12,.29,300)[:,None]; H=c+u*q; T=c+u*.29+w*np.linspace(-.07,.07,120)[:,None]; H=np.concatenate([H,T,T+u*.02,T-u*.02]); pts.append(H); col.append(np.tile([1,.3,.1],(len(H),1)))
        e=b.k['LeftHand']; r_=qmul(Q[i,e],qinv(b.rq[e])); c=P[i,e]+qrot(Q[i,e],g['acc']['Left']['centre']); u=qrot(r_,g['acc']['Left']['rep'][:,0]); H=c+u*np.linspace(-.05,.5,300)[:,None]; pts.append(H); col.append(np.tile([.2,.8,1],(len(H),1)))
        E=np.stack(np.meshgrid(np.linspace(-.27,.27,60),[.773],np.linspace(.41,.59,20)),-1).reshape(-1,3); pts.append(E); col.append(np.tile([.5,.5,.2],(len(E),1)))
        V=np.concatenate(pts); r.append(vue(V,np.ones(len(V)),np.concatenate(col),w=170,angle=a))
    R.append(np.concatenate(r,1))
Image.fromarray(np.concatenate(R)).save(sys.argv[1],quality=85)
