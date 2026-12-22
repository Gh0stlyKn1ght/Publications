"""Single Linux host teaching benchmark. Uses common monotonic clock.
Not suitable for cross-host one-way latency. No physical control."""
import argparse
import csv
import math
import time
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from std_msgs.msg import String

def quantile(values, p):
    v = sorted(values)
    return v[max(0, math.ceil(len(v)*p)-1)]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("role", choices=("read","write"))
    ap.add_argument("--count", type=int, default=100)
    ap.add_argument("--rate", type=float, default=20)
    ap.add_argument("--size", type=int, default=1024, help="ASCII padding bytes")
    ap.add_argument("--reliability", choices=("reliable","best_effort"), default="reliable")
    ap.add_argument("--output", default="bench-results.csv")
    a = ap.parse_args()
    if not (1 <= a.count <= 100000 and 0 < a.rate <= 1000 and 0 <= a.size <= 1048576):
        ap.error("count 1..100000; rate 0..1000 Hz; padding 0..1048576 B")
    rclpy.init()
    node = Node("yard_bench_"+a.role)
    qos = QoSProfile(depth=100, reliability=(ReliabilityPolicy.RELIABLE if a.reliability=="reliable" else ReliabilityPolicy.BEST_EFFORT))
    rows = []
    seen = set()
    try:
        if a.role == "write":
            pub = node.create_publisher(String, "/yard/bench", qos)
            deadline = time.monotonic()+15
            while rclpy.ok() and pub.get_subscription_count() == 0 and time.monotonic()<deadline:
                rclpy.spin_once(node, timeout_sec=0.1)
            if not rclpy.ok() or pub.get_subscription_count() == 0:
                print("No matching subscription; check topic, RMW/domain, QoS")
                return
            pad = "x"*a.size
            start = time.monotonic()
            for seq in range(a.count):
                if not rclpy.ok():
                    break
                wait = start+seq/a.rate-time.monotonic()
                if wait > 0:
                    time.sleep(wait)
                msg = String(data=f"{seq},{time.monotonic_ns()},{pad}")
                pub.publish(msg)
            # Allow bounded tail time; does not guarantee remote receipt.
            time.sleep(2)
            print("Writer complete.")
        else:
            def received(msg):
                now = time.monotonic_ns()
                try:
                    s, t, _ = msg.data.split(",", 2)
                    seq, sent = int(s), int(t)
                    if not 0 <= seq < a.count or now < sent:
                        return
                    rows.append((seq, sent, now, (now-sent)/1e6))
                    seen.add(seq)
                except (ValueError, OverflowError):
                    return
            subscription = node.create_subscription(String, "/yard/bench", received, qos)
            print("Reader ready (one writer per trial). Ctrl+C ends a lossy trial.")
            first_deadline = time.monotonic()+60
            while rclpy.ok() and len(seen)<a.count:
                rclpy.spin_once(node, timeout_sec=0.2)
                if not rows and time.monotonic()>first_deadline:
                    print("No data in 60 s."); break
    except KeyboardInterrupt:
        pass
    finally:
        if a.role == "read":
            with open(a.output, "w", newline="") as f:
                w=csv.writer(f); w.writerow(("seq","send_ns","recv_ns","latency_ms")); w.writerows(rows)
            if rows:
                unique=len({r[0] for r in rows})
                vals=[r[3] for r in rows]
                print(f"unique={unique}/{a.count}; missing={a.count-unique}; duplicate={len(rows)-unique}")
                print("p50/p95/p99 ms:", *(round(quantile(vals,p),3) for p in (.5,.95,.99)))
            else:
                print("No samples recorded.")
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
if __name__ == "__main__":
    main()
