"""Offline arithmetic and source-specific IFAC 2026 model.
The research approximation assumes independent loss, unicast and
fixed per-message byte accounting; not a measured network."""
import argparse
import math

def rounds(p, n):
    # Stable tail sum for expectation of max of N geometric variables.
    q = 1-p**3
    out = 0.0
    k=0
    while k < 1_000_000:
        if k == 0:
            term = 1.0
        elif q == 0:
            break
        else:
            x=q**k
            if x == 0:
                break
            term = -math.expm1(n*math.log1p(-x))
        out += term
        if k and term < 1e-12:
            break
        k+=1
    return out

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--size", type=int, required=True)
    ap.add_argument("--hz", type=float, required=True)
    ap.add_argument("--receivers", type=int, default=1)
    ap.add_argument("--capacity-mbps", type=float, default=30)
    ap.add_argument("--utilization", type=float, default=.6)
    ap.add_argument("--research", action="store_true")
    ap.add_argument("--success", type=float, default=.85)
    ap.add_argument("--heartbeat", type=float, default=.1)
    ap.add_argument("--hb-bytes", type=int, default=32)
    ap.add_argument("--ack-bytes", type=int, default=32)
    a=ap.parse_args()
    if not(a.size>=0 and a.hz>0 and 1<=a.receivers<=1000 and a.capacity_mbps>0
           and 0<a.utilization<=1 and 0.1<=a.success<=1 and a.heartbeat>0
           and a.hb_bytes>=0 and a.ack_bytes>=0):
        ap.error("positive sizes/rates/capacity; utilization (0,1]; success [0.1,1]; 1..1000 readers")
    mbps=8*a.size*a.hz*a.receivers/1e6
    limit=a.capacity_mbps*a.utilization
    print(f"Useful offered payload: {mbps:.5f} Mbit/s; budget: {limit:.5f} Mbit/s")
    print("Payload-only estimate:", "within" if mbps<=limit else "over", "budget")
    if a.research:
        lam=min(rounds(a.success,a.receivers)*a.hz,1/a.heartbeat)
        data=a.receivers*a.size*a.hz/a.success
        ctrl=a.receivers*(a.hb_bytes+a.success*a.ack_bytes)*lam
        print(f"Model: heartbeat rounds/s={lam:.3f}; data={data:.2f} B/s; control={ctrl:.2f} B/s; total={data+ctrl:.2f} B/s")
if __name__ == "__main__":
    main()
