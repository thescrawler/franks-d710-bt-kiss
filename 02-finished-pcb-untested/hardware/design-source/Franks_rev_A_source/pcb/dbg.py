src=open('finish.py').read().split("# ---------- ground pour")[0];exec(src)
for net in('CC1','DB3','USB_DM'):
    O=[o for o in objs() if o[0]==net];par=list(range(len(O)))
    def fd(a):
        while par[a]!=a:a=par[a]
        return a
    for i in range(len(O)):
        for j in range(i):
            if set(O[i][1])&set(O[j][1]) and dist(O[i][2],O[j][2])<=0: par[fd(i)]=fd(j)
    c={}
    for i,o in enumerate(O): c.setdefault(fd(i),[]).append(o)
    print(net)
    for v in c.values(): print('  ',[(o[3],o[1],[round(q,2) for q in o[2][1]]) for o in v][:7],len(v))
