# Signal Yard lab instructions

Juan Carlos Nevarez · [Checklist](CHECKLIST.md) · [Scripts](labs/)

Run commands from the labs directory. Keep all credentials and raw evidence private. Stop previous processes between exercises. For a two-VM trial, localhost discovery cannot cross hosts. Use only isolated lab interfaces and restore localhost afterwards.

## Lab 00

**Set up a clean, isolated lab**

Pass when you can demonstrate the following. Record Jazzy, domain 18, localhost scope and active RMW in each shell.

The ROS 2 examples target Ubuntu 24.04 LTS with ROS 2 Jazzy, Bash, Python 3 and the Fast DDS RMW initially. Use the official installation guide [04]; the book does not duplicate fast-changing repository setup. A Linux VM on your existing machine is fine. Do not connect real actuators. Use your own isolated VM or lab network and only capture your own traffic.

### Every new terminal
Run these commands in each ROS terminal. The domain number is a teaching convention, not an access-control mechanism.
```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=18
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
unset ROS_STATIC_PEERS ROS_DISCOVERY_SERVER ROS_SUPER_CLIENT
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
ros2 daemon stop
printenv ROS_DISTRO ROS_DOMAIN_ID RMW_IMPLEMENTATION
```
Expected configuration: Jazzy, 18, rmw_fastrtps_cpp. If a previous experiment used security, open a clean shell and unset ROS_SECURITY_ENABLE, ROS_SECURITY_KEYSTORE, ROS_SECURITY_STRATEGY and ROS_SECURITY_ENCLAVE_OVERRIDE.

Install missing demo packages using the configured Jazzy apt repository:
```bash
sudo apt install ros-jazzy-demo-nodes-cpp \
  ros-jazzy-demo-nodes-py ros-jazzy-std-msgs \
  ros-jazzy-rmw-cyclonedds-cpp ros-jazzy-sros2
```
Commands assume those packages are available for your installation. Use a separate Python virtual environment for the native DDS lab in chapter 02; do not pip-install into your ROS system interpreter.

### Record the baseline
```bash
ros2 doctor --report
ip -brief address
ip route
dpkg -l 'ros-jazzy-rmw*' | grep '^ii'
```
Save the relevant output privately, including OS, ROS distribution, RMW packages and test date. Do not paste host addresses, credentials, private keys or sensitive logs into public issues.
> SAFETY | All exercises use harmless simulated telemetry and test strings. Discovery scope reduces accidental exposure but is not a firewall, identity check or authorization control.

## Lab 01

**Send the first signal**

Pass when you can demonstrate the following. Receive battery_ok repeatedly and record observed frequency.

Start two terminals prepared using the Workbench page. We will use a toy message instead of a motor command.

Terminal A:
```bash
ros2 topic pub -r 2 /yard/telemetry \
  std_msgs/msg/String "{data: 'battery_ok'}"
```
Terminal B:
```bash
ros2 topic echo /yard/telemetry
```
You should see repeated messages containing battery_ok. They are generated in a loop, not fetched by the subscriber. Open a third terminal and run:
```bash
ros2 topic list -t
ros2 topic info /yard/telemetry --verbose
ros2 topic hz /yard/telemetry
```
Expected: a String topic, at least one publisher and one subscriber, and a received rate near 2 Hz when the machine is healthy. The rate is an observation, not a guarantee. Ctrl+C stops each command.

### Change one thing
Stop Terminal B. The publisher still exists. Start a second echo terminal. Now both listeners receive new messages. Stop one listener and observe the other. Why did the publisher not need to change its code?

Try the same echo command on /yard/other. Do you receive any data? Stop it after the prediction is confirmed. Restart the real listener.
### Record and explain
- Draw a publisher, topic and two subscribers. Mark the data flow.
- Write down the offered rate and the received rate. Why could they differ?
- Explain why a topic name is not an authenticated identity.
> CHECKPOINT | You have produced and consumed simulated robot data without assigning a destination address in the application. This is the mental model we will build on. [06]

## Lab 02

**Talk native DDS**

Pass when you can demonstrate the following. Observe changing sequence, isolate reader on 19, then restore 18 and delivery.

We will use Cyclone DDS Python bindings outside ROS 2 so the native entities are visible. Keep this native DDS experiment in an isolated VM. Open Terminal A and B, create the environment once, and activate it in both. [07]
```bash
python3 -m venv ~/dds-native
source ~/dds-native/bin/activate
python -m pip install cyclonedds
```
If a compatible wheel is unavailable, install the platform dependencies or build Cyclone DDS using the vendor instructions. Record the installed version with python -m pip show cyclonedds. The provided native.py uses the current tutorial API; verify it against your installed version.

Run the supplied lab file (from the lab kit) in both terminals:
```bash
# Terminal A
python native.py read

# Terminal B
python native.py write
```
The script creates a DomainParticipant in domain 18, a typed Topic named YardNative, and either a DataReader or a DataWriter. The writer sends a changing sequence number. The reader uses take_iter to retrieve samples. Native DDS and ROS name/type conventions differ: this native topic is deliberately not /yard/telemetry.

### Think like an engineer
Open native.py. Locate the type, participant, topic, and endpoint creation. Change the domain only in the reader from 18 to 19, then restart it. Predict the result before running. Restore 18 when finished.

In the successful case, write down two received samples. Compare the type field names with the strings produced by the first ROS CLI lab.
> CHECKPOINT | You should be able to distinguish a DDS participant from a writer, and a topic from a single sample. If the native lab fails to install, retain the design exercise and continue with the ROS labs while resolving the binding version.

## Lab 03

**Inspect the graph**

Pass when you can demonstrate the following. Identify publisher, subscriber, type and endpoint QoS.

Prepare three terminals. Start the standard talker and listener:
```bash
# Terminal A
ros2 run demo_nodes_cpp talker
# Terminal B
ros2 run demo_nodes_py listener
# Terminal C
ros2 node list
ros2 node info /talker
ros2 topic info /chatter --verbose
ros2 interface show std_msgs/msg/String
```
Read the output instead of looking only for a success message. Identify the publisher node, topic, type, reliability, durability and subscriber. The CLI graph reflects discovery and metadata known to the inspecting node. It does not prove application callback execution.

### Locate the right layer
If the talker prints messages but the listener does not, which checks belong at which boundary? Start with the environment, topic name and type. Look at QoS. Then look at logs and network configuration. Avoid immediately changing multiple settings.

Run ros2 doctor --report again. Compare the current middleware with the workbench baseline. Find the ROS distribution, installed RMW and interface type. Stop all demo processes after the lab.
### From robotics to security
Identify three places a malicious or erroneous input could enter this path. For example: a compromised publisher, an unauthorized network participant, or malformed data reaching a parser. Name one control per layer. Do not attempt unauthorized traffic injection.
> CHECKPOINT | Your diagram should show the ROS graph, RMW and DDS/transport as distinct boundaries. If you can see /chatter but the listener is silent, you still have work to do. [05,06]

## Lab 04

**Break and restore discovery**

Pass when you can demonstrate the following. Demonstrate domain isolation and recovery with fresh graph evidence.

Reuse the two CLI commands from Lab 01. Start the publisher in domain 18. Stop the subscriber. In its terminal change only the domain:
```bash
export ROS_DOMAIN_ID=19
ros2 daemon stop
ros2 topic echo /yard/telemetry std_msgs/msg/String
```
Observe for ten seconds, then Ctrl+C. Expected: no matching data from domain 18. Restore:
```bash
export ROS_DOMAIN_ID=18
ros2 daemon stop
ros2 topic echo /yard/telemetry std_msgs/msg/String
```
Expected: telemetry resumes. Domain ID separated logical peers, not trust boundaries. A different process on the same reachable domain may still participate if no security is enforced.

### Troubleshooting map
| Observation | First check |
|---|---|
| No node or topic | Environment, domain, discovery range, interface, peer route. |
| Topic appears; no data | Type, requested/offered QoS, authorization, data path. |
| Data appears sporadically | Rate, resource limits, loss, scheduling, callbacks. |
| CLI differs from app | Daemon environment and discovery visibility. |
### Optional two-host extension
Use only two owned VMs on an isolated network. In both, replace LOCALHOST with SUBNET, restart processes and ensure the same domain and RMW. Verify routes and permitted traffic. Compare results with the same-host lab. Restore LOCALHOST before later labs. If the hosts cannot discover each other, investigate multicast, routing, interface selection, and firewall logs instead of disabling protections. [08]
> CHECKPOINT | Record the failing condition, the fix, and observed recovery. A logical DDS domain is not a safety-rated boundary or an access policy.

## Lab 05

**Diagnose a QoS mismatch**

Pass when you can demonstrate the following. Show incompatible QoS and restored delivery with one change.

Use the isolated workbench environment. This time we deliberately choose different QoS settings on a harmless string topic.

Terminal A:
```bash
ros2 topic pub -r 5 --qos-reliability best_effort \
  /yard/telemetry std_msgs/msg/String "{data: 'ok'}"
```
Terminal B:
```bash
ros2 topic echo --qos-reliability reliable \
  /yard/telemetry std_msgs/msg/String
```
Expected: the endpoints are discoverable but do not exchange matching data; an incompatible QoS warning may appear. In Terminal C:
```bash
ros2 topic info /yard/telemetry --verbose
```
Stop Terminal B. Change only reliability:
```bash
ros2 topic echo --qos-reliability best_effort \
  /yard/telemetry std_msgs/msg/String
```
Expected: messages now appear. Flag names are ROS CLI options; use ros2 topic pub --help or echo --help if your build differs.
### Your experiment log
| Trial | Offered | Requested | Expected | Observed |
|---|---|---|---|---|
| A | Best effort | Reliable | No delivery | |
| B | Best effort | Best effort | Delivery | |
| C | Reliable | Best effort | Delivery | |
Run C by restarting the writer with reliable and keeping the best-effort reader. Why is the compatibility direction asymmetric?
> CHECKPOINT | Be able to explain why a topic can appear in the graph while a subscriber never receives it. Check QoS, not just network connectivity. [09]

## Lab 06

**Test late joining and safe fallback**

Pass when you can demonstrate the following. Compare late readers and reject a 301 ms sample under the 300 ms rule.

The kit contains latched.py, a ROS Python publisher that creates a reliable, transient-local writer for /yard/status, sends one status value and remains alive. Start it, wait until it prints "status written", and then start a late reader in another prepared terminal:
```bash
python3 latched.py
# Second terminal, after the value is written:
ros2 topic echo --qos-durability transient_local \
  --qos-reliability reliable /yard/status std_msgs/msg/String
```
Expected: the late reader obtains the retained "ready" value. Run a second reader requesting volatile instead. It should not obtain the previously written sample. It would receive future compatible writes. Quit both readers and stop the writer. With the writer gone, there is no promised retained historical value from that writer for a new reader.

### Model a watchdog before writing robot code
A simulated battery monitor updates every 100 ms. Your design specifies that data older than 300 ms is not usable. Evaluate each case:
| Last valid update age | Result |
|---|---|
| 42 ms | Accept if all other checks pass. |
| 250 ms | Accept if all other checks pass. |
| 301 ms | Reject and transition to designed safe state. |
| Sequence regresses | Reject or handle a verified restart epoch. |
This is a teaching threshold, not a certified robot requirement. Real thresholds depend on hazards, control-loop timing and measurements. Do not wire results to motors.
> CHECKPOINT | Explain the difference between retaining a sample for late readers, dropping expired samples in middleware, and enforcing freshness where a decision is made. [09]

## Lab 06B

**Beyond the standard ROS profile**

Pass when you can demonstrate the following. Count samples for each of two keys on YardBattery.

Native DDS exposes more controls than typical ROS-level QoS profiles. Use them deliberately when your system needs the behavior. A keyed data model lets a single logical topic carry state for multiple assets. With history and resource limits, the choice of key and the number of active instances affect memory requirements.

Exclusive ownership allows compatible DDS readers to select an eligible writer for an instance according to ownership strength. Shared ownership permits multiple writers to contribute. Strength arbitration is not authorization or certified failover; an unavailable writer and physical controller state must be handled by the application.

Partitions group DDS publishers and subscribers within a domain. They are matching criteria, not confidentiality or access control. Content-filtered topics express a selection on sample fields; filtering location and traffic savings depend on implementation. Time-based filtering can limit the rate at which a reader needs data. DDS also includes resource limits, destination order, presentation, transport priority and additional policies beyond common ROS presets. [01,25,26]

### Try keyed state in the native binding
Activate the chapter 02 venv. Run the supplied keyed.py in separate terminals.
```bash
python keyed.py read
# Then another terminal:
python keyed.py write
```
The writer alternates between two robot IDs on YardBattery. The ID is a DDS key; an ID change identifies a different instance, not a different topic. Record samples per instance. The key declaration and QoS API are binding-specific [25]. Compare with the ordinary unkeyed ROS String examples.

> SECURITY LENS | A robot ID or high ownership strength is not proof of identity. Access controls must approve the producing participant; the receiving application still checks whether that participant is permitted to speak for the data instance.

## Lab 07

**Observe packets without interfering**

Pass when you can demonstrate the following. Identify discovery and explain the observed payload path with evidence.

Use a dedicated isolated two-VM network you own, or an isolated single VM with local DDS networking. Do not capture a shared school or production network. Use Wireshark's interface list to select the lab interface, then the display filter rtps. Start capture before starting the Lab 01 endpoints. A Fast DDS shared-memory path may leave no user-data RTPS packets on the wire; two VMs can force a network path.

Inspect the packet dissection and try to identify:
- SPDP participant announcement and any endpoint discovery traffic.
- A DATA submessage, if the network transports user data.
- HEARTBEAT and ACKNACK activity, if reliable delivery is configured.

Repeat Lab 05 with reliable on both endpoints. Compare to the best-effort run. Not all control messages appear in every run; record what your capture actually contains. The diagram on the previous page is a teaching model, not a guaranteed sequence.

### What you should log
| Attribute | Trial evidence |
|---|---|
| Transport and interface | |
| Topic / type and QoS | |
| Discovery observed? | |
| Data visible? | |
| Reliability submessages? | |
Keep captures private; unencrypted packets may contain real data or metadata. Use only the toy messages in this book. Close capture and return discovery range to LOCALHOST.
> CHECKPOINT | Explain the difference between IP fragmentation and RTPS fragmentation. A blank capture is not proof that nothing communicated. Look at interface, transport, filters and process placement. [03,10]

## Lab 08

**Compare two RMW implementations**

Pass when you can demonstrate the following. Compare both RMWs under identical settings and restore baseline.

Before switching, stop all earlier nodes and CLI processes. In each terminal choose the same RMW. Start the baseline talker/listener with Fast DDS, then repeat with Cyclone DDS. The Cyclone RMW must be installed (see Workbench).
```bash
# In every terminal for trial A
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
ros2 daemon stop
# Then start the Lab 03 demo in separate terminals.
```
Stop all nodes and the daemon. Trial B:
```bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
ros2 daemon stop
# Repeat the same demo with the same domain and scope.
```
Use ros2 doctor --report and ros2 topic info /chatter --verbose. Record the middleware version, time to first observed delivery and whether the actual message content is correct. Repeat each trial three times. Startup timing with a CLI and human stopwatch is approximate, not a benchmark.

| Trial | RMW | Starts? | Receive? | First-data time |
|---|---|---|---|---|
| A1-A3 | Fast DDS | | | |
| B1-B3 | Cyclone DDS | | | |
### Advanced question
If you later use a discovery server, its role is discovery. It does not necessarily route user traffic. If a DDS writer cannot reach a reader's advertised data locator, the graph may appear healthy but delivery fail. Routers and bridges add their own trust and availability boundaries.

Restore Fast DDS for the following security tutorial unless your chosen secure RMW has been verified.
> CHECKPOINT | Same application, different middleware. Record the change rather than claiming the fastest implementation after one trial. [11,12]

## Lab 09

**Build your baseline**

Pass when you can demonstrate the following. Save separate CSVs, receive counts, gaps and latency percentiles for each trial.

Use bench.py from the kit. It sends strings with a sequence number, a local monotonic timestamp and configurable ASCII padding. It is intentionally a teaching benchmark, not a precision network benchmark. Run on one Linux host only; it compares two local monotonic clocks.
```bash
# Terminal A: start reader before writer
python3 bench.py read --count 100 --reliability reliable
# Terminal B: publish 100 samples
python3 bench.py write --count 100 --rate 20 --size 1024 \
  --reliability reliable
```
The reader writes bench-results.csv and prints received samples, sequence gaps and approximate p50/p95/p99 callback latencies when done or interrupted. The writer waits for a matching subscription (bounded timeout). Stop the reader with Ctrl+C if loss prevents reaching the count. Allow discovery before measuring.

### Compare three variables, one at a time
| Experiment | Rate | Padding | Reliability |
|---|---|---|---|
| Baseline | 20 Hz | 1,024 B | Reliable |
| Payload | 20 Hz | 65,536 B | Reliable |
| Rate | 100 Hz | 1,024 B | Reliable |
| Delivery | 20 Hz | 1,024 B | Best effort (both sides) |
Create a new CSV per trial. The padding is extra application bytes, not total serialized packet size. Repeat after switching RMW or security only once you have a baseline. Record clock, process topology, and runtime versions. Do not compare one-host results with networked results as though they were the same.
> CHECKPOINT | Report measured values alongside your exact test setup. Label estimates and illustrative numbers. A script that prints p99 does not prove it meets a real robot deadline.

## Lab 10

**Find the real delivery path**

Pass when you can demonstrate the following. Document evidence for the transport path and any unknown copy counts.

Run Lab 09 with a modest payload and record results in two controlled configurations: separate processes on one host; then separate owned hosts on an isolated network if available. For cross-host latency, do not compare the script's monotonic timestamp across hosts. Compare delivered rate, gaps and CPU, or use an appropriately synchronized measurement tool.

### A design exercise
A 4 MiB frame at 30 Hz is 120 MiB/s of raw application payload. If an implementation made three full buffer copies, the copied bytes alone would be 360 MiB/s, ignoring reads, writes and other processing. This is an arithmetic example, not a measurement.

| Delivery model | Which copies might disappear? |
|---|---|
| Serialized network path | None assumed; serialization and buffers may copy. |
| Shared-memory transport | Some network-path overhead; application copies may remain. |
| Shared history / data-sharing | Writer-to-reader transfer copy may disappear. |
| Compatible writer/reader loans | Application-to-writer and reader-to-application copies may disappear. |
Before claiming zero-copy, identify the buffer allocation and lifetime at each boundary. Use vendor traces, profiler evidence and documented capability checks; a faster graph is not proof. Check sample size, pool exhaustion, reader lag and whether a fallback transport was used.
### Further reading
Read the Fast DDS zero-copy example [13] and Data-sharing constraints [14]. Draw the path used by your chosen version; annotate where encryption or access protections apply.
> CHECKPOINT | You can now explain which copies a technology removes, under what conditions, and which protections may change when you enable it. Do not repeat an isolated microsecond benchmark as a universal DDS guarantee.

## Lab 11

**Budget a camera link**

Pass when you can demonstrate the following. Reproduce 15.72864 Mbit/s and compare fanout against 18 Mbit/s.

Run the supplied budget.py offline (no ROS required). It computes a first-order payload budget and the optional research model on the next spread.
```bash
python3 budget.py --size 65536 --hz 30 \
  --receivers 1 --capacity-mbps 30 --utilization 0.6
```
Expected useful offered traffic: about 15.73 Mbit/s; planning budget: 18 Mbit/s. Repeat with two and three receivers, then reduce the size to 16,384 bytes. In the chart, the 18 Mbit/s planning line stays constant while useful demand grows with fanout.
### Fragmentation and history
For a standard 1500-byte IPv4 path, 1500 minus 20-byte IPv4 and 8-byte UDP headers gives a theoretical UDP payload budget of 1472 bytes if there are no options or encapsulation. That includes RTPS headers; it is not the maximum user-data sample. IPv6, tunnels, VPNs and other MTUs change it. Check actual path and vendor parameter meaning.

A rough memory estimate for a fixed-size stream is payload size x retained depth x instances. Actual memory may be larger due to serialized data, buffers and metadata. At 512 KiB and depth 10, payload storage alone is 5 MiB per history. The writer and readers may have separate storage unless a compatible sharing mechanism is used.

Test compression, smaller frames, reduced rate or keeping high-bandwidth perception local before attempting exotic timing knobs.
> CHECKPOINT | Show the calculation, units, capacity source and headroom decision. Change one experimental variable at a time.

## Lab 12

**A model you can inspect**

Pass when you can demonstrate the following. Reproduce 6364.34 B/s and record the heartbeat sweep with assumptions.

This is an optional advanced spread. The IFAC model uses r for publication period in seconds, unlike the earlier paper's rate notation. To avoid drift, call the period T here; T = 1/f. For independent per-packet success p, each attempt succeeds with probability p. Under its simplified model, mean data attempts are 1/p. [16]

| Symbol | Meaning | Example |
|---|---|---|
| T | Publish period (seconds) | 0.2 |
| h | Heartbeat period (seconds) | 0.1 |
| p | Packet success probability | 0.85 |
| B, H, A | Data, heartbeat and ACK bytes | 1000, 32, 32 |
| N | Independent unicast readers | 1 |
Using the paper's single-reader model, expected rate in bytes/s is:
```text
lambda = min(1/(p^3*T), 1/h)
R = B/(T*p) + (H + p*A)*lambda
```
The first term estimates data including repair; the second includes control messages. The heartbeat-demand model assumes success across heartbeat, data and acknowledgment. The multi-reader extension models expected cleanup rounds across readers and multiplies per-reader traffic under unicast assumptions. See [16], equations 5-6, not a universal capacity predictor.

```bash
python3 budget.py --research --size 1000 --hz 5 \
  --success 0.85 --heartbeat 0.1 --receivers 1
```
Expected teaching calculation: about 6,364 bytes/s including the modeled control traffic. Sweep heartbeat period 0.05, 0.075, 0.1 and 0.2 s. Observe where the control-rate cap changes. The optional multiple-reader calculation uses the paper's expected maximum geometric cleanup rounds. The model is for the assumptions in [16]; it does not directly predict fragmentation, MAC contention, correlated losses, processing delay, security overhead or worst-case latency.
> CHECKPOINT | Identify a feasible operating point using the link budget, then measure it. Do not confuse a model with a production requirement.

## Lab 13

**Design an embedded boundary**

Pass when you can demonstrate the following. Draw MCU and agent boundaries and specify safe handling for each failure.

No development board is required for this architecture exercise. This is a design-only lab; a real board requires a supported micro-ROS distribution, transport, firmware toolchain and hardware-specific setup. [18]

A rover has an MCU sending a simulated encoder value at 50 Hz. The agent on the onboard computer publishes robot state to the network. Draw the UART/UDP connection, process boundaries and application consumers.
### Threat and failure worksheet
| Event | Expected safe handling |
|---|---|
| Agent restarts | Client detects/reconnects; distinguish old and new session/state. |
| Cable disconnected | Local device identifies missing communication; safe state remains local. |
| MCU resets | Establish fresh identity/session; do not reuse stale commands. |
| Malformed sensor value | Reject outside valid range; record event. |
| Agent compromised | Limit its permissions and network reach; revoke/replace credentials. |
### Optional extension
If you have a supported board, follow the official micro-ROS getting-started tutorial and transmit a harmless simulated sensor value instead of connecting actuators. Record firmware version, agent version, transport, QoS and reset behavior. Test disconnect and reconnect with outputs disabled.
> CHECKPOINT | Explain the difference between the XRCE client-agent connection and DDS participants on the ROS side. Describe a failure in each layer and what must happen safely.

## Lab 14

**Write the threat model before hardening**

Pass when you can demonstrate the following. Map each trust boundary to a threat, control and verification step.

Create a simple data flow diagram for Signal Yard. The only executable topic in this lab is /yard/telemetry; /yard/status is retained lab state. Other names below are proposed design examples, not real control channels.
| Actor | May publish | May read |
|---|---|---|
| Simulated battery sensor | /yard/telemetry | None required |
| Status controller | /yard/status | /yard/telemetry |
| Dashboard | None | /yard/telemetry, /yard/status |
| Diagnostic tools | None by default | Explicitly approved topics only |
| Unapproved process | None | None |
What assets matter? Telemetry integrity, confidentiality when appropriate, command authorization, timely delivery, recovery, availability and the physical safety of a real robot. Identify the assets and the people or processes responsible.

### Use this four-question method
- What are we building? List nodes, topics, interface boundaries and data types.
- What can go wrong? Include spoofed identity, unauthorized access, excessive traffic, parser bugs, replay/staleness and key loss.
- What will we do about it? Select controls at the right layer.
- How do we know it worked? Test both valid and invalid cases in an owned lab.
Do not use real student or operational data. Preserve only test evidence. Document residual risk: DDS encryption does not prevent all denial of service, physical compromise, a trusted compromised publisher or unsafe application decisions.
> CHECKPOINT | Your threat model must include a denied action, a permitted action, a failure mode, and a recovery plan. If you cannot tell who should read and write a topic, you cannot enforce useful access control.

## Lab 15

**Establish a secured ROS 2 demo**

Pass when you can demonstrate the following. Prove delivery with both valid enclaves and Enforce enabled.

Use Fast DDS in the isolated workbench; support depends on build. The official Jazzy SROS 2 tutorial supplies the workflow. [21] Stop all earlier nodes. Create a new practice keystore only once in a private directory:
```bash
mkdir -p ~/dds-security-lab
cd ~/dds-security-lab
ros2 security create_keystore ./keystore
ros2 security create_enclave ./keystore /yard/talker
ros2 security create_enclave ./keystore /yard/listener
```
In both prepared terminals:
```bash
export ROS_SECURITY_KEYSTORE="$HOME/dds-security-lab/keystore"
export ROS_SECURITY_ENABLE=true
export ROS_SECURITY_STRATEGY=Enforce
ros2 daemon stop
```
Terminal A:
```bash
ros2 run demo_nodes_cpp talker --ros-args --enclave /yard/talker
```
Terminal B:
```bash
ros2 run demo_nodes_py listener --ros-args --enclave /yard/listener
```
Expected: the listener receives /chatter and both processes launch using their security artifacts. If not, check the installed RMW's security support, exact paths and certificate validity. The generated demo policy is a starting point; it is not a least-privilege production permission design. Inspect the signed policy and tutorial before modifying access rules.

Do not put a keystore, CA private key, certificate signing key or private credentials into Git. A certificate alone is not a secret, but its associated private key is. Store lab artifacts in the private VM.
> CHECKPOINT | Validate permitted communication with enforced security. Save sanitized logs only, not secret material.

## Lab 16

**Perform positive and negative tests**

Pass when you can demonstrate the following. Document enforced failure with missing credentials and successful restoration.

Continue Lab 15 while the secured talker is running. In a separate prepared terminal, explicitly disable security and attempt the ordinary listener for this toy demo:
```bash
unset ROS_SECURITY_KEYSTORE ROS_SECURITY_STRATEGY
export ROS_SECURITY_ENABLE=false
ros2 run demo_nodes_py listener
```
Expected for the tutorial's protected setup: the unconfigured listener does not receive protected /chatter messages. Stop it after observing. In the same terminal enable enforced security and use a nonexistent enclave:
```bash
export ROS_SECURITY_ENABLE=true
export ROS_SECURITY_STRATEGY=Enforce
export ROS_SECURITY_KEYSTORE="$HOME/dds-security-lab/keystore"
ros2 run demo_nodes_py listener --ros-args --enclave /yard/missing
```
Expected: startup fails rather than silently downgrading. Run the valid listener again using /yard/listener. Confirm recovery. [21]

These tests validate missing/unconfigured credentials and enforced startup. They do not prove per-topic least privilege. To validate authorization, use the official ROS 2 access-control tutorial [23], generate a restricted policy for a separate test identity, and test an approved read against a prohibited publish of a harmless topic. Record the actual result and policy version; do not edit signed permissions in place.

| Test | Expected | Observed |
|---|---|---|
| Valid secured identity | Delivery | |
| No credentials | No protected data | |
| Missing enclave + Enforce | Startup fails | |
| Restricted identity | Only allowed action | |
> CHECKPOINT | Stop all processes and open clean terminal shells after testing. If an expected denial succeeds, record it as a failure, isolate the lab, and inspect governance, permissions, RMW support and the actual transport.

## Lab 16B

**Explicit authorization**

Pass when you can demonstrate the following. Show allowed, explicitly denied and restored traffic with policy evidence.

Lab 16 tested absence of credentials and enforcement; now we test a valid identity whose allowed topic is restricted. Use a fresh, disposable lab identity and the official access controls walkthrough [23]. This tutorial distinguishes ROS names from native DDS topic names: /chatter normally corresponds to rt/chatter on DDS-backed ROS 2.

### Policy design
| Item | Required result |
|---|---|
| Subject | Certificate subject must match the actual enclave identity. |
| Domain | 18 in the Signal Yard lab, not the example domain 0. |
| Publish | Demo talker may write chatter, required ROS system topics and its necessary service traffic. |
| Subscribe | Demo listener may read chatter and ROS traffic required for its operation. |
| Default | DENY other protected actions. |
| Signature | Permissions file signed with the authorized Permissions CA. |
Use the official tutorial to modify a backed-up permissions.xml or generate it with create_permission. Preserve the generated subject, validity and required ROS discovery, parameter and logging permissions; adapt enclave names and domain. Do not copy hardcoded dates or the tutorial's domain blindly. Re-sign the updated permissions using the official workflow. Apply equivalent restrictions to both identities. Never publish the CA private key.

### Test the denied action
With policy and Enforce enabled, run the allowed demo. Then stop the talker and test:
```bash
ros2 run demo_nodes_cpp talker --ros-args   --enclave /yard/talker --remap chatter:=/yard/denied_demo
```
Expected: creation or protected use of that unapproved endpoint is rejected. Verify both application logs and the absence of prohibited traffic; do not count a graph label alone as proof. Restore the original approved topic and verify normal delivery. Record the exact policy digest and observed outcome.
> FIELD RULE | A credential is not a universal key. Separate identities by role and limit allowed topic, service and management behavior. Test permission changes before deploying them.

## Lab 17

**Make a production runbook**

Pass when you can demonstrate the following. Rehearse rollback and verify the original configuration and delivery.

The original edition included XML recipes. Treat them as version-dependent experiments, not verified drop-in settings. CycloneDDS configuration uses CYCLONEDDS_URI to select a file; recent documentation exposes interface configuration, AllowMulticast, peers and watermarks. Older XML samples may use obsolete interface element names. [24]

For your owned isolated test network, write a configuration record before changing anything:
```text
OS and ROS distro:
RMW and underlying vendor/version:
Domain + discovery scope:
Network interface(s), route, peers:
Topic type, QoS, resource limits:
Security build, enclave, policy digest:
Expected delivery and lockout behavior:
Known-good configuration / rollback:
```
Do not disable multicast without a working alternative discovery plan. Do not enable host networking just because a container cannot discover peers; evaluate its loss of isolation and configure appropriate network reachability.

### Migration case study
Legacy robots may use remote method invocation (RMI), RPC, Ice, or CORBA. The key migration decision is which behavior should be an event/state stream and which needs request/response semantics. The original book's RoboComp case reported performance benefits from a specific Ice-to-DDS implementation; do not assume those throughput and jitter results apply to modern ROS 2. The source identification was incomplete, so numerical claims are not repeated here.

Design a bridge with bounded queues, explicit schema mapping, timeouts, duplicate handling and tests. Treat it as a trust boundary. Migrate one harmless stream first. Retain rollback and compare semantics and latency, not only speed.
> CHECKPOINT | A usable runbook states what changed, how to verify it and how to return to a known-good configuration. It is not a collection of unexplained XML.

## Lab 18

**Signal Yard: build a small secure fleet**

Pass when you can demonstrate the following. Demonstrate three roles, recovery, access controls and documented measurements.

You have reached the engineering phase. Build a toy telemetry network, not a robot with live motors. You will demonstrate discovery, data delivery, failure handling and security evidence.

### The requirements
- Three roles: simulated sensor, status process, and read-only dashboard.
- DDS-backed ROS 2 RMW with documented version and platform.
- /yard/telemetry: harmless simulated data; choose QoS based on freshness.
- /yard/status: retained readiness state; demonstrate late joining.
- A documented threat model, network isolation and a separate SROS 2 positive/negative test.
- A bandwidth estimate, controlled benchmark, recovery test and runbook.

### Milestones
01. Draw the application-to-transport architecture and each data flow.
02. Run Labs 01, 05 and 06; show normal delivery, mismatch and late join.
03. Compare Fast DDS and Cyclone DDS if installed; preserve evidence.
04. Run the security demo and negative tests; document limitations.
05. Simulate disconnect/restart with harmless messages; record the outcome.
> FINAL TARGET | A system you can explain, reproduce, troubleshoot and defend is worth more than a system you can only launch.
### What success looks like
| Evidence | Acceptance criterion |
|---|---|
| Architecture | Shows data, discovery, management and trust boundaries; labels DDS vs ROS. |
| Data model | Explicit messages, semantics, units or harmless toy values, and documented topic types. |
| QoS | Offers/requests justified; normal and mismatch behavior recorded. |
| Networking | Same-host vs network path distinguished; scope and route documented. |
| Performance | Raw calculation with units, repeated observations, configuration and limitations. |
| Security | Secured valid demo, missing-credential/enclave test, authorization follow-up clearly identified. |
| Resilience | Harmless restart or connection-loss test with recovery criteria. |
| Reproducibility | Versions, commands, log location, reset procedure and source links. |
### Final oral exam
1. What does DDS provide that a raw socket does not?
2. How does SPDP differ from SEDP?
3. Why can a topic be discovered but not deliver data?
4. Why does reliable QoS not guarantee a deadline?
5. What is the difference between shared memory and zero-copy?
6. Why is a domain ID not a security boundary?
7. Which controls prevent unauthorized participation and which prevent unsafe values?
8. What must a performance claim include before another engineer can reproduce it?

Write your responses first. Use the next pages to check your reasoning. Revisit any chapter you cannot explain. If you plan to use this knowledge in a real robot, move from toy experiments to a documented hazard analysis and professionally reviewed system validation.
> GH0STLY FIELD NOTE | Learn what the machine actually does, not what the marketing material says it should do. Test your assumptions. Save your evidence. Fix the layer that is broken.

## References

[01] Object Management Group. Data Distribution Service (DDS), v1.4 (2015). https://www.omg.org/spec/DDS/1.4

[02] Object Management Group. DDS Extensible and Dynamic Topic Types (DDS-XTypes), v1.3. https://www.omg.org/spec/DDS-XTypes/1.3

[03] Object Management Group. DDS Interoperability Wire Protocol (DDSI-RTPS), v2.5. https://www.omg.org/spec/DDSI-RTPS/2.5

[04] Open Robotics. ROS 2 Jazzy installation documentation. https://docs.ros.org/en/jazzy/Installation.html

[05] Open Robotics. ROS 2 Jazzy RMW implementations. https://docs.ros.org/en/jazzy/Installation/RMW-Implementations.html

[06] Open Robotics. Understanding topics (Jazzy). https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Topics/Understanding-ROS2-Topics.html

[07] Eclipse Cyclone DDS. Python tutorial. https://cyclonedds.io/docs/cyclonedds/latest/getting_started/py_tutorial/index.html

[08] Open Robotics. Configuring environment (Jazzy). https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Configuring-ROS2-Environment.html

[09] Open Robotics. Quality of Service settings (Jazzy). https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Quality-of-Service-Settings.html

[10] Open Robotics. Examining network traffic (Jazzy). https://docs.ros.org/en/jazzy/Tutorials/Advanced/Security/Examine-Traffic.html

[11] Open Robotics. Working with multiple RMW implementations (Jazzy). https://docs.ros.org/en/jazzy/How-To-Guides/Working-with-multiple-RMW-implementations.html

[12] eProsima. Fast DDS environment variables, including ROS_DISCOVERY_SERVER and ROS_SUPER_CLIENT; check installed release. https://fast-dds.docs.eprosima.com/en/3.x/fastdds/env_vars/env_vars.html

[13] eProsima. Fast DDS zero-copy communication. https://fast-dds.docs.eprosima.com/en/latest/fastdds/use_cases/zero_copy/zero_copy.html

[14] eProsima. Fast DDS 2.14.8 Data-sharing delivery. https://fast-dds.docs.eprosima.com/en/v2.14.8/fastdds/transport/datasharing.html

[15] Lee, S.; Kim, T.; Chae, J.; Park, K.-J. Optimizing ROS 2 Communication for Wireless Robotic Systems (2025), arXiv:2508.11366. https://arxiv.org/abs/2508.11366

[16] Lee, D.-H.; Cho, M.; Park, K.-J. Traffic-Aware Optimization of ROS 2 DDS Latency for Multi Node Communication over Lossy Networks. IFAC World Congress preprint (2026), equations 5-6 and Table 2. https://skoge.folk.ntnu.no/prost/proceedings/ifac2026_IFACWC26_preprints/files/2642.pdf

[17] Object Management Group. DDS-XRCE, v1.0. https://www.omg.org/spec/DDS-XRCE/1.0

[18] micro-ROS / eProsima. Middleware architecture, ERF (2021); platform docs at micro.ros.org. https://micro.ros.org/download/2021-04-13-ERF-eprosima.pdf

[19] Object Management Group. DDS Security specification, v1.2 (2026); prior 1.1 version also available. https://www.omg.org/spec/DDS-SECURITY/

[20] eProsima. Fast DDS 3.4.x Security plugin documentation. https://fast-dds.docs.eprosima.com/en/3.4.x/fastdds/security/security.html

[21] Open Robotics. Setting up security (Jazzy), SROS 2 tutorial. https://docs.ros.org/en/jazzy/Tutorials/Advanced/Security/Introducing-ros2-security.html

[22] CISA. Industrial control systems advisories (lookup specific affected products and versions). https://www.cisa.gov/news-events/ics-advisories

[23] Open Robotics. Setting access controls (Jazzy). https://docs.ros.org/en/jazzy/Tutorials/Advanced/Security/Access-Controls.html

[24] Eclipse Cyclone DDS. Runtime configuration. https://cyclonedds.io/docs/cyclonedds/latest/config/runtime_config.html

[25] Eclipse Cyclone DDS Python bindings. Working with IDL and key annotations. https://cyclonedds.io/docs/cyclonedds-python/latest/idl.html

[26] eProsima. Standard QoS policies, including ownership and ownership strength. https://fast-dds.docs.eprosima.com/en/3.x/fastdds/dds_layer/core/policy/standardQosPolicies.html

[27] Maggi, F. et al. A Security Analysis of the Data Distribution Service (DDS) Protocol. Trend Micro Research et al. https://documents.trendmicro.com/assets/white_papers/wp-a-security-analysis-of-the-data-distribution-service-dds-protocol.pdf

[28] Canadian Centre for Cyber Security. Multiple Data Distribution Service Implementations security advisory, referencing CISA ICSA-21-315-02, 2021. https://www.cyber.gc.ca/en/alerts/control-systems-multiple-data-distribution-service-implementations-security-advisory

[29] Canonical. CVE-2021-38425; vendor/package status and historical affected versions. https://ubuntu.com/security/CVE-2021-38425
