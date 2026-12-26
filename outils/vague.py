#!/usr/bin/env python3
"""Ajoute une vague de définitions difficiles au jeu, sans toucher au code.
  python3 outils/vague.py etat                    -> compte, et mots courts à renforcer
  python3 outils/vague.py connus MOT MOT ...      -> dit lesquels sont déjà dans le jeu
  python3 outils/vague.py verifie vague.txt       -> contrôle seulement
  python3 outils/vague.py ajoute vague.txt "2 janvier 2027, 5 h"  -> contrôle puis écrit index.html
vague.txt : une ligne par définition, mot=définition (« ~mot=définition » pour un mot rare, force Max).
Mot déjà connu : la définition s'ajoute à la fin de sa liste. Mot nouveau : il est créé.
Dictionnaire : npm pack an-array-of-french-words, décompressé dans /tmp (/tmp/package/index.json)."""
import re,sys,json,unicodedata,pathlib
P=pathlib.Path(__file__).resolve().parent.parent/'index.html'
n=lambda s:re.sub('[^A-Z]','',unicodedata.normalize('NFD',s.replace('œ','oe').replace('Œ','OE')).upper())
H=P.read_text(encoding='utf-8')
def bloc(i):
    m=re.search(r'id="?%s"?[^>]*>(.*?)</script>'%i,H,re.S);return m.span(1)
def lire(i):
    a,b=bloc(i);return {l.split('=',1)[0]:l.split('=',1)[1].split('|') for l in H[a:b].strip().split('\n')}
B={i:lire(i) for i in('lex','lexn','lexr')}
ou=lambda w:next((i for i in B if w in B[i]),None)
dures=lambda L:sum(x[0]=='!' for x in L)
def etat():
    T=[(w,L) for i in B for w,L in B[i].items()]
    print(len(T),'mots,',sum(dures(L) for _,L in T),'définitions difficiles')
    for k,s in((2,8),(3,3)):print(f'mots de {k} lettres avec moins de {s} définitions difficiles :',*sorted(w for w,L in T if len(w)==k and dures(L)<s))
def controle(f):
    D=set(n(w) for w in json.load(open('/tmp/package/index.json')));tout={x.lstrip('!').lower() for i in B for L in B[i].values() for x in L};bon=[];refus=0
    for l in open(f,encoding='utf-8'):
        l=l.strip()
        if not l:continue
        rare=l[0]=='~';w,_,x=l.lstrip('~').partition('=');W=n(w);x=x.strip();t=[n(y) for y in re.split(r"[^\wœŒ]+",x)]
        e=None
        if not x:e='définition vide'
        elif not 2<=len(W)<=9:e='longueur du mot'
        elif not ou(W) and W not in D:e='hors dictionnaire'
        elif re.search(r'[<>|=\\`&@]',x) or x[0]=='!':e='caractère interdit'
        elif len(x)>40:e='définition trop longue (%d)'%len(x)
        elif x.lower() in tout:e='définition déjà présente'
        elif W in t or len(W)>3 and any(len(y)>3 and (W[:-1] in y or y[:-1] in W) for y in t):e='le mot est dans sa définition'
        if e:refus+=1;print('REFUS',l,'->',e);continue
        tout.add(x.lower());bon.append((W,x,rare))
    print(len(bon),'acceptées,',refus,'refusées');return bon
def ajoute(f,version):
    global H
    if not re.fullmatch(r'[0-9a-zéû ,]{8,40}',version):sys.exit('version invalide')
    av={i:{w:list(L) for w,L in B[i].items()} for i in B}
    for W,x,rare in controle(f):B[ou(W) or('lexr' if rare else 'lexn')].setdefault(W,[]).append('!!'+x)
    for i in B:
        for w,L in av[i].items():assert B[i][w][:len(L)]==L # les parties en cours gardent leurs définitions
        a,b=bloc(i);H=H[:a]+'\n'.join(w+'='+'|'.join(L) for w,L in sorted(B[i].items()))+H[b:]
    H,k=re.subn(r'Version du [^<]*?\d+ h\.','Version du '+version+'.',H);assert k==1,k
    P.write_text(H,encoding='utf-8');etat()
c=sys.argv[1] if len(sys.argv)>1 else ''
if c=='etat':etat()
elif c=='connus':print('déjà là :',*[w for w in map(n,sys.argv[2:]) if ou(w)]);print('nouveaux :',*[w for w in map(n,sys.argv[2:]) if not ou(w)])
elif c=='verifie':controle(sys.argv[2])
elif c=='ajoute':ajoute(sys.argv[2],sys.argv[3])
else:print(__doc__)
