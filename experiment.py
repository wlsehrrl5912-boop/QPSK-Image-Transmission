"""Reproducible experiment and single-image demo. Run from any directory."""
import argparse, csv, math, json, platform, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
from modem import transmit, ber, encode, decode, modulate, demodulate, G, H
ROOT = Path(__file__).resolve().parents[1]
SAMPLE=ROOT/'data'/'sample.bmp'

def generate_sample(path=SAMPLE):
    """Original synthetic test chart, no third-party image or license."""
    a = np.tile(np.linspace(20,230,96,dtype=np.uint8),(96,1))
    im = Image.fromarray(a); d=ImageDraw.Draw(im)
    d.rectangle((5,5,90,90),outline=255,width=2)
    d.ellipse((17,16,78,77),fill=45,outline=245,width=2)
    d.polygon([(48,22),(29,55),(45,55),(39,72),(68,43),(50,43)],fill=250)
    d.rectangle((10,80,86,87),fill=220)
    for x in range(12,85,8): d.rectangle((x,81,x+3,86),fill=25)
    path.parent.mkdir(parents=True,exist_ok=True); im.save(path)

def read_image(path):
    with Image.open(path) as im:
        return np.array(im.convert('L'),dtype=np.uint8)

def psnr(a,b):
    mse=np.mean((a.astype(float)-b.astype(float))**2)
    return float('inf') if mse==0 else float(10*np.log10(255**2/mse))

def restore(a,db,coded,basis,seed):
    bits=np.unpackbits(a.ravel()); recovered,rx,flagged,raw=transmit(bits,db,np.random.default_rng(seed),coded,basis)
    return np.packbits(recovered).reshape(a.shape), ber(bits,recovered), rx, flagged,raw

def test():
    assert not np.any((G@H.T)%2)
    words=np.unpackbits(np.arange(16,dtype=np.uint8)[:,None],axis=1)[:,4:].ravel()
    code=encode(words)
    assert np.array_equal(decode(code)[0],words)
    for p in range(7):
        corrupt=code.copy().reshape(-1,7); corrupt[:,p]^=1
        assert np.array_equal(decode(corrupt.ravel())[0],words)
    for n in (1,2,5,12):
        b=np.arange(n,dtype=np.uint8)%2; s,p=modulate(b); assert np.array_equal(demodulate(s,p),b)
    a=read_image(SAMPLE)
    for coded in (False,True):
        out,err,*_=restore(a,np.inf,coded,'info',0)
        assert err==0 and np.array_equal(a,out)
    print('PASS: G*H^T=0; all 16 messages x 7 single-bit errors; QPSK padding; BMP lossless round trip.')

def demo(path,db,basis,out,seed=2026):
    a=read_image(path); out.mkdir(parents=True,exist_ok=True)
    fig,axs=plt.subplots(1,3,figsize=(10.5,3.8)); axs[0].imshow(a,cmap='gray',vmin=0,vmax=255); axs[0].set_title('Original')
    metrics=[]
    for ax,coded,name in zip(axs[1:],(False,True),('Uncoded','Hamming (7,4)')):
        b,e,rx,flag,raw=restore(a,db,coded,basis,seed)
        p=psnr(a,b); metrics.append(dict(method=name,ber=e,psnr=p,raw_ber=raw,flagged_words=flag))
        ax.imshow(b,cmap='gray',vmin=0,vmax=255); ax.set_title(f'{name}\nBER {e:.3%} | PSNR {p:.2f} dB')
        Image.fromarray(b).save(out/('restored_hamming.bmp' if coded else 'restored_uncoded.bmp'))
        print(f'{name:15s} BER={e:.6f}  PSNR={p:.2f} dB  syndrome flags={flag}')
    for ax in axs: ax.axis('off')
    fig.suptitle(f'Image transmission | {basis} bit Eb/N0 = {db:g} dB'); fig.tight_layout(); fig.savefig(out/'image_comparison.png',dpi=170); plt.close(fig)
    return metrics

def run(out):
    out.mkdir(parents=True,exist_ok=True); test()
    rng=np.random.default_rng(20261213); n=200_000; trials=5; dbs=np.arange(-2,11,2); rows=[]
    for db in dbs:
        counts=np.zeros(3,dtype=int)
        for _ in range(trials):
            bits=rng.integers(0,2,n,dtype=np.uint8)
            for j,(coded,basis) in enumerate([(False,'info'),(True,'channel'),(True,'info')]):
                rec,*_=transmit(bits,db,rng,coded,basis); counts[j]+=np.count_nonzero(rec!=bits)
        theory=0.5*math.erfc(math.sqrt(10**(db/10)))
        rows.append(dict(db=int(db),bits=n*trials,uncoded=counts[0]/(n*trials),hamming_channel=counts[1]/(n*trials),hamming_info=counts[2]/(n*trials),theory=theory,uncoded_errors=int(counts[0]),channel_errors=int(counts[1]),info_errors=int(counts[2])))
    with (out/'ber.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
    fig,ax=plt.subplots(figsize=(8.2,4.8)); x=[r['db'] for r in rows]; floor=1/(n*trials)
    for key,label,style in [('theory','Uncoded theory','k--'),('uncoded','Uncoded measured','o-'),('hamming_channel','Hamming: same channel-bit energy','s-'),('hamming_info','Hamming: same information-bit energy','^-')]:
        vals=np.array([r[key] for r in rows]); ax.semilogy(x,np.maximum(vals,floor),style,label=label)
        if key!='theory':
            z=vals==0; ax.scatter(np.array(x)[z],np.full(z.sum(),floor),marker='v',facecolors='none',edgecolors='gray',s=65)
    ax.set(xlabel='Eb/N0 (dB; basis per legend)',ylabel='Information bit error rate',ylim=(5e-7,0.4)); ax.grid(True,which='both',alpha=.25); ax.legend(fontsize=8); fig.text(.5,.015,'Zero observed errors shown at 1/N (open triangle); not a BER estimate.',ha='center',fontsize=8); fig.tight_layout(rect=(0,.045,1,1)); fig.savefig(out/'ber_curve.png',dpi=170); plt.close(fig)
    a=read_image(SAMPLE); bits=np.unpackbits(a.ravel()); fig,axs=plt.subplots(1,3,figsize=(10.5,3.5),sharex=True,sharey=True)
    for ax,db in zip(axs,[0,4,8]):
        _,rx,_,_=transmit(bits,db,np.random.default_rng(77)); ax.scatter(rx[:2000].real,rx[:2000].imag,s=4,alpha=.22); ax.axvline(0,color='gray'); ax.axhline(0,color='gray'); ax.scatter([-2**-.5,-2**-.5,2**-.5,2**-.5],[-2**-.5,2**-.5,-2**-.5,2**-.5],marker='x',c='black'); ax.set(title=f'{db} dB',xlabel='I',xlim=(-2.5,2.5),ylim=(-2.5,2.5),aspect='equal'); ax.grid(alpha=.2)
    axs[0].set_ylabel('Q'); fig.tight_layout(); fig.savefig(out/'constellation.png',dpi=170); plt.close(fig)
    images=[]
    for db in [0,4,8]:
        for basis in ('channel','info'):
            m=demo(SAMPLE,db,basis,out/f'image_{basis}_{db}dB')
            for item in m: images.append(dict(db=db,basis=basis,**item))
    with (out/'image_metrics.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=images[0]); w.writeheader(); w.writerows(images)
    (out/'environment.json').write_text(json.dumps(dict(python=sys.version.split()[0],numpy=np.__version__,matplotlib=matplotlib.__version__,pillow=Image.__version__,os=platform.platform()),indent=2))
    print('Experiment finished:',out)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--mode',choices=['experiment','demo','test'],default='experiment'); p.add_argument('--image',type=Path,default=SAMPLE); p.add_argument('--db',type=float,default=4); p.add_argument('--basis',choices=['info','channel'],default='info'); p.add_argument('--out',type=Path,default=None); args=p.parse_args()
    if not SAMPLE.exists(): generate_sample()
    if args.mode=='test': test()
    elif args.mode=='demo': demo(args.image,args.db,args.basis,args.out or ROOT/'results'/'demo')
    else: run(args.out or ROOT/'results')
if __name__=='__main__': main()
