"""Numerical checks for the exact-rate and noisy-gate notes. These test the stated steps; they are not proofs."""
import numpy as np, sys
from math import log, log2, sqrt, ceil, comb
rng=np.random.default_rng(7)
def Lam(x,M=200000):
    s=0;t=x
    for _ in range(M):
        s+=t/(1-t); t*=x
        if t<1e-18: break
    return s
# ---------- upper-bound exponent, optimised over (beta,m) ----------
def log2W(q,b,eps,beta,m):
    r=q*q; S=0;t=1.
    for j in range(1,m+1): t*=r; S+=t/(1-beta-t)
    g=2*t/(1-beta-t)
    e=1/beta+b*S+g*(2+b*r/(1-r))
    return e+log2(m)+log2(log(1/eps)), e
def best(q,b,eps=.01):
    r=q*q; o=(1e99,)
    for beta in np.geomspace(1e-4*(1-r),(1-r)/2,160):
        for m in sorted({int(round(x)) for x in np.geomspace(1,60/(1-r)+5,70)}):
            v,e=log2W(q,b,eps,beta,m)
            if v<o[0]: o=(v,e,beta,m)
    return o
def closed(q,b,eps=.01):
    r=q*q; D=sum(r**j/(1-r**j)**2 for j in range(1,20000)); m=max(1,ceil(log(4*b/(1-r)**2)/log(1/r)))
    beta=min((1-r)/2,1/sqrt(2*D*b))
    return b*Lam(r)+2*sqrt(2*D*b)+2/(1-r)+3, log2W(q,b,eps,beta,m)[1]
def v2rate(q,b):
    r=q*q
    G=r*(b/(1-r)+2+2*q*sqrt(2*b/(1-r))) if b*r>=2*(1-r) else r*(4+b*(1+r)/(1-r))
    return (1+sqrt(G))**2/(1-r)
print("exponent log2(1/delta): v2 paper | new optimised | new closed form (>= its own exact value) | k*Lambda")
for q in (.5,.9,.99):
    for b in (5,13,100,1000,10000):
        c,ce=closed(q,b); assert ce<=c+1e-9,(ce,c)
        print(q,b,*(f"{x:.5g}" for x in (v2rate(q,b),best(q,b)[1],c,b*Lam(q*q))))
# ---------- block overlap inequality on random quantum dynamics ----------
def depol(X,n,q):
    X=X.reshape((2,)*(2*n))
    for i in range(n):
        t=np.trace(X,axis1=i,axis2=n+i)/2
        Y=np.zeros_like(X)
        for a in (0,1):
            ix=[slice(None)]*(2*n); ix[i]=a; ix[n+i]=a; Y[tuple(ix)]=t
        X=q*X+(1-q)*Y
    return X.reshape(2**n,2**n)
def haar(d):
    z=rng.normal(size=(d,d))+1j*rng.normal(size=(d,d)); Q,R=np.linalg.qr(z); return Q*(np.diag(R)/abs(np.diag(R)))
def pnorm(G,p):
    w=np.clip(np.linalg.eigvalsh(G),0,None); return np.mean(w**p)**(1/p)
def inj(X,n,k,U,s):
    t=X.reshape(2**k,2**(n-k),2**k,2**(n-k)).trace(axis1=0,axis2=2)
    return U@np.kron(s,t)@U.conj().T
worst=9; cnt=0
for trial in range(1500):
    n=int(rng.integers(2,5));k=int(rng.integers(1,n));q=rng.uniform(.2,.98);r=q*q;d=2**n
    m=int(rng.integers(1,6));beta=rng.uniform(.02,.98)*(1-r)
    if trial%2: U0=np.eye(d)[rng.permutation(d)].astype(complex)      # classical reversible
    else: U0=haar(d)
    w=rng.dirichlet(np.ones(d)*rng.choice([.05,.3,3])); V=np.eye(d) if trial%2 else haar(d)
    G0=d*(V*w)@V.conj().T; X=G0
    S=0
    for j in range(1,m+1):
        s=np.zeros((2**k,)*2,complex); s[0,0]=1
        X=depol(inj(X,n,k,U0,s),n,q); S+=r**j/(1-beta-r**j)
    ev,E=np.linalg.eigh(X); M=E[:,:d//2]@E[:,:d//2].conj().T          # adversarial: half-space where output is smallest
    lhs=np.trace(M@X).real/d
    c=1-r**m/(1-beta); rhs=2**(-1/beta-k*S)*pnorm(G0,c)
    worst=min(worst,log2(lhs/rhs)); cnt+=1
    assert lhs>=rhs*(1-1e-9)
print(f"block overlap inequality: {cnt} adversarial cases, 0 violations, smallest log2(lhs/rhs)={worst:.3f}")
