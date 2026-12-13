"""Gray QPSK and Hamming(7,4), coherent baseband AWGN channel."""
import numpy as np

# Codeword positions 1,2,4 are parity; 3,5,6,7 are information.
G = np.array([[1,1,1,0,0,0,0],[1,0,0,1,1,0,0],
              [0,1,0,1,0,1,0],[1,1,0,1,0,0,1]], dtype=np.uint8)
H = np.array([[1,0,1,0,1,0,1],[0,1,1,0,0,1,1],
              [0,0,0,1,1,1,1]], dtype=np.uint8)
DATA_POS = [2,4,5,6]

def encode(bits):
    """4 information bits -> 7 coded bits, binary matrix product."""
    return ((bits.reshape(-1,4) @ G) % 2).ravel()

def decode(bits):
    """Syndrome locates a single-bit error; multiple errors may miscorrect."""
    words = bits.reshape(-1,7).copy()
    s = (words @ H.T) % 2
    pos = s @ np.array([1,2,4])
    rows = np.flatnonzero(pos)
    words[rows, pos[rows]-1] ^= 1
    return words[:,DATA_POS].ravel(), int(len(rows))

def modulate(bits):
    """Unit average symbol energy; separate sign decisions are Gray mapping."""
    pad = len(bits) % 2
    pair = np.pad(bits, (0,pad)).reshape(-1,2).astype(float)
    return ((1-2*pair[:,0])+1j*(1-2*pair[:,1]))/np.sqrt(2), pad

def demodulate(symbols, pad=0):
    bits = np.column_stack((symbols.real<0, symbols.imag<0)).astype(np.uint8).ravel()
    return bits[:-pad] if pad else bits

def transmit(bits, db, rng, coded=False, basis='info'):
    """db = Eb/N0 for information bits (info) or transmitted bits (channel).
    Energy per symbol Es=1. Effective code rate R=4/7 when coded.
    N0=1/(2*R*gamma) for info basis, R=1 for channel basis.
    """
    if basis not in ('info','channel'):
        raise ValueError('Unknown energy basis')
    if coded and len(bits)%4:
        raise ValueError('Information bit count must be divisible by 4')
    tx = encode(bits) if coded else bits
    sym, pad = modulate(tx)
    r = 4/7 if coded and basis=='info' else 1.0
    sigma = np.sqrt(1/(4*r*10**(db/10))) if np.isfinite(db) else 0.0
    received = sym + sigma*(rng.standard_normal(sym.size)+1j*rng.standard_normal(sym.size))
    raw = demodulate(received,pad)
    recovered, flagged = decode(raw) if coded else (raw,0)
    return recovered, received, flagged, float(np.mean(raw!=tx))

def ber(a,b):
    return float(np.mean(a!=b))
