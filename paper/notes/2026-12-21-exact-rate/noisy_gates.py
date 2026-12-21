"""Monte Carlo of the depth-two noisy-gate memory (fan-out layer, noise, wiring + majority layer, noise).
Fresh qubits per step k=(d+1)N. For each size: median lifetime over random fixed wirings (illustration only)."""
import numpy as np, sys
from multiprocessing import Pool
def life(a):
    N,d,p,seed=a; rng=np.random.default_rng(seed); runs=1500; tmax=700
    perm=rng.permutation(N*d); x=np.zeros((runs,N),bool); fails=0
    for t in range(tmax):
        y=np.repeat(x,d,axis=1); y^=rng.random(y.shape,dtype=np.float32)<p
        x=y[:,perm].reshape(runs,N,d).sum(2)>d/2
        x^=rng.random(x.shape,dtype=np.float32)<p
        bad=x.sum(1)>N/2; fails+=int(bad.sum()); x[bad]=False
    return runs*tmax/max(fails,1)
if __name__=="__main__":
    jobs=[(N,d,p,1000*N+s) for d,p,Ns in ((3,.05,(5,9,13,17,21)),(5,.08,(5,9,13,17,21)),(3,.12,(9,17,33,65))) for N in Ns for s in range(15)]
    with Pool() as P: r=P.map(life,jobs,chunksize=2)
    for i in range(0,len(jobs),15):
        N,d,p,_=jobs[i]; v=np.sort(r[i:i+15])
        print(f"d={d} q={1-2*p:.2f} N={N:3d} k={(d+1)*N:3d} median lifetime={v[7]:.4g}  (min {v[0]:.3g}, max {v[-1]:.3g})")
