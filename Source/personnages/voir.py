import glb, numpy as np, sys
for c in ['bran_rig','mira_rig','julian_t_rig','habitants/garde','habitants/hester','habitants/ilse','habitants/lysandre','habitants/orvane','habitants/reine']:
    G=glb.Glb(c+'.glb'); n=G.noms; P=G.repos_t; k=lambda x:n.index(x)
    f=P[k('LeftToeBase')]-P[k('LeftFoot')]; bras=P[k('LeftForeArm')]-P[k('LeftArm')]; print(c,len(n),'ecart liaison',G.ecart.round(4),'tete',P[k('Head')].round(2),'pied',f.round(2),'bras g',(bras/np.linalg.norm(bras)).round(2),'hanche',P[k('Hips')].round(2))
    for a in('idle','walking'):
        p,q,d=G.clip(a); print('   ',a,round(d,2),'hanche',p[0,k('Hips')].round(2),'->',p[-1,k('Hips')].round(2),'pied g',p[0,k('LeftFoot')].round(2))
