# Author validation checklist

Copy [the run log](labs/lab-log.md) per attempt. Keep raw evidence private. Check a box after a passing run and cleanup. Record failures and blocked tests separately. Retain the original failure when retesting.

- [ ] [00 · Set up a clean, isolated lab](LABS.md#lab-00) · Record Jazzy, domain 18, localhost scope and active RMW in each shell.
- [ ] [01 · Send the first signal](LABS.md#lab-01) · Receive battery_ok repeatedly and record observed frequency.
- [ ] [02 · Talk native DDS](LABS.md#lab-02) · Observe changing sequence, isolate reader on 19, then restore 18 and delivery.
- [ ] [03 · Inspect the graph](LABS.md#lab-03) · Identify publisher, subscriber, type and endpoint QoS.
- [ ] [04 · Break and restore discovery](LABS.md#lab-04) · Demonstrate domain isolation and recovery with fresh graph evidence.
- [ ] [05 · Diagnose a QoS mismatch](LABS.md#lab-05) · Show incompatible QoS and restored delivery with one change.
- [ ] [06 · Test late joining and safe fallback](LABS.md#lab-06) · Compare late readers and reject a 301 ms sample under the 300 ms rule.
- [ ] [06B · Beyond the standard ROS profile](LABS.md#lab-06b) · Count samples for each of two keys on YardBattery.
- [ ] [07 · Observe packets without interfering](LABS.md#lab-07) · Identify discovery and explain the observed payload path with evidence.
- [ ] [08 · Compare two RMW implementations](LABS.md#lab-08) · Compare both RMWs under identical settings and restore baseline.
- [ ] [09 · Build your baseline](LABS.md#lab-09) · Save separate CSVs, receive counts, gaps and latency percentiles for each trial.
- [ ] [10 · Find the real delivery path](LABS.md#lab-10) · Document evidence for the transport path and any unknown copy counts.
- [ ] [11 · Budget a camera link](LABS.md#lab-11) · Reproduce 15.72864 Mbit/s and compare fanout against 18 Mbit/s.
- [ ] [12 · A model you can inspect](LABS.md#lab-12) · Reproduce 6364.34 B/s and record the heartbeat sweep with assumptions.
- [ ] [13 · Design an embedded boundary](LABS.md#lab-13) · Draw MCU and agent boundaries and specify safe handling for each failure.
- [ ] [14 · Write the threat model before hardening](LABS.md#lab-14) · Map each trust boundary to a threat, control and verification step.
- [ ] [15 · Establish a secured ROS 2 demo](LABS.md#lab-15) · Prove delivery with both valid enclaves and Enforce enabled.
- [ ] [16 · Perform positive and negative tests](LABS.md#lab-16) · Document enforced failure with missing credentials and successful restoration.
- [ ] [16B · Explicit authorization](LABS.md#lab-16b) · Show allowed, explicitly denied and restored traffic with policy evidence.
- [ ] [17 · Make a production runbook](LABS.md#lab-17) · Rehearse rollback and verify the original configuration and delivery.
- [ ] [18 · Signal Yard: build a small secure fleet](LABS.md#lab-18) · Demonstrate three roles, recovery, access controls and documented measurements.

## Release review

- [ ] Resolve all failures and repeat blocked tests.
- [ ] Recheck changed commands against the final proof in a clean VM.
- [ ] Record tested versions, commit and limitations. Review public files for secrets.
