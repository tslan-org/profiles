# Robotics Profile

A profile for on-body robotics networks built on IEEE 802.1AS, IEEE 1722, IEEE 1722.1, and selected IEEE 802.1 TSN mechanisms from IEC/IEEE 60802-2026 and IEEE 802.1DG-2025. It covers synchronized multi-joint actuation, coherent multimodal perception, coexistence with AVB media under bounded interference, and end-to-end black-channel integrity.

Version: 1.0-draft

---

## 1. Scope

On-body robots carry two workloads over the same physical harness: high-rate closed-loop actuation (typically 1 to 4 kHz) with tight round-trip latency bounds, and multimodal perception (cameras, LiDAR, IMUs, force/torque sensors, tactile arrays, microphones, and speakers) that needs a single shared hardware timebase. This profile defines how bridges, controllers, and endpoints share one Ethernet fabric while still providing bounded latency and bandwidth to standard AVB media streams on shared trunks.

This profile specifies:

- **Time synchronization:** the Working Clock domain of the AVB Core Profile, separate from Universal Time, with fast lock on internal links and a safe response to clock loss (§2).
- **Traffic classes, VLANs, and shaping:** an eight-priority mapping, for ports with eight or four queues, that places SR Class C and a shaped safety priority above IEEE 802.1BA SR Classes A and B, plus worst-case latency budgets for robotics traffic and AVB media (§3).
- **Layer-2 transport framing:** packed payloads for cyclic commands, joint state, and safety heartbeats, carried as `ACF_GPC` messages in IEEE 1722 TSCF or NTSCF frames (§4).
- **End-to-end black-channel integrity:** a Castagnoli CRC-32C protecting `data_id`, `gpc_msg_id`, `avtp_timestamp`, and the payload, together with sequence and epoch restart rules, deadline verification, and a deterministic actuator safety state machine (§5).
- **Discovery and startup:** static fast-boot bindings for core body streams, alongside IEEE 1722.1 ATDECC for enumeration, configuration, and hot-swappable tools (§6).

Control laws, kinematics, perception algorithms, and system-level functional safety certification are out of scope.

### 1.1 Roles

- **Bridge:** an IEEE 802.1Q / TSN bridge (a standalone switch, zonal switch, or Linux TSN bridge) that forwards robotics, AVB, and best-effort frames, relays IEEE 802.1AS time, and enforces traffic shaping and ingress policing.
- **Controller:** a compute node that receives cyclic joint state and sensor streams, computes motion targets, and transmits cyclic command streams paced by Working Clock time. In this profile "controller" alone means this role. An ATDECC controller (IEEE 1722.1-2021) is always named as such.
- **Safety supervisor:** a logical role (hosted on a dedicated safety MCU or on the controller) that monitors system health and periodically emits `SafetyHeartbeat` frames that authorize torque enablement separately for each logical safety group.
- **Actuator or zonal endpoint:** a single-joint motor controller, sensor node, or zonal gateway that receives command and heartbeat frames, enforces the safety state machine, latches physical outputs at Working Clock deadlines, and emits telemetry frames.

### 1.2 Conformance Tiers

Each bridge or endpoint implementation shall declare one of two conformance tiers and shall implement the mechanisms that the table below requires for that tier:

| Tier | Typical Hardware | Required Mechanisms | Worst-Case Limb Latency Constraint |
|------|------------------|---------------------|------------------------------------|
| **Tier 1 (Baseline)** | Gigabit trunks, Linux endpoints (such as the `igc` driver) or embedded prototypes, 100 Mb/s limb links with a bounded MTU | IEEE 802.1AS, 802.1Q VLAN/PCP, CBS (802.1Qav), PSFP (802.1Qci) on bridges, §5 E2E integrity | Shall satisfy the store-and-forward cycle budget of §3.2 |
| **Tier 2 (Hard-Cyclic)** | Production TSN switches and limb daisy-chains (100BASE-T1, 1000BASE-T1) | All Tier 1 mechanisms, plus TAS (802.1Qbv); recommended Frame Preemption (802.1Qbu / 802.3br); optional FRER (802.1CB) on torso rings and optional draft P802.1ASds on 10BASE-T1S hands | Sub-cycle deterministic delivery across multi-hop limb chains |

### 1.3 Physical Zones and Logical Safety Groups

As in automotive zonal architectures (IEEE 802.1DG-2025), this profile separates **physical hardware zones** (Zonal Control Units or switch boards placed at structural boundaries) from **logical safety and stream groups** (software and protocol isolation domains).

The number and placement of physical zones, as well as the assignment of logical `group_id` values (0 through 15), are left to the implementer, so that the profile applies equally to humanoids, quadrupeds, mobile manipulators, and single-arm robots.

- **Physical zones** are a hardware packaging and cabling choice; the wire protocol does not mandate a fixed number of zones.
- **Logical safety groups (`group_id`, 0 through 15)** define independent stream IDs, implicit E2E `data_id` bindings, PSFP ingress filters, and enable bits in `active_group_mask`, at no hardware cost. The safety coupling policy (which groups stop together on a fault) is configured in the safety supervisor rather than hardwired to physical switch boxes.

**Recommended humanoid layout (informative).** For a bipedal humanoid, three physical zones with their boundaries at the neck and the waist minimize trunk cabling and avoid a separate switch PCB in each limb. **ZCU-Head**, reached across the neck by one 1000BASE-T1 link with optional PoDL, serves the cameras, LiDAR, head IMU, AAF microphones and speakers, and neck actuators, and stays powered during motor STO, though its neck actuators lose torque as all other actuators do. **ZCU-Upper**, in the torso, holds the central compute, the main TSN switch, the Working Clock grandmaster, the BMS, and direct shoulder ports for both arms; where needed, the hands connect at the wrists over 10BASE-T1S. **ZCU-Lower**, in the pelvis, holds the pelvis TSN switch, the pelvis IMU, the locomotion STO hub, and direct hip ports for both legs, and is fed by one 1000BASE-T1 trunk across the waist. Within these three physical zones, an implementer may assign separate logical groups to the torso/waist, head/neck, left arm, right arm, left leg, right leg, left hand, and right hand, and couple the torso and legs as one locomotion safety group while letting each arm and each hand enter damping and Safe Torque Off independently.

### 1.4 Relation to Other Profiles

A robot often carries microphones, speakers, and cameras alongside its control loops. This profile allows endpoints conforming to the **Basic Audio Profile**, **Extended Audio Profile**, **Basic Video Profile**, **Extended Video Profile**, or **Voice Assistant Profile** to operate unmodified on shared 1 Gb/s robot trunks (typically 1 to 3 hops), provided the bridge satisfies the coexistence rules of §2.1 and §3:

- **Clock domain:** IEEE 802.1AS Domain 0 remains active with BTCA whenever any AVB media endpoint is present (§2.1).
- **Priorities and VLAN:** Priorities 3 and 2 remain IEEE 802.1BA SR Class A and SR Class B, in VLAN 2. Robotics sensor streams that do not feed a control loop may use these classes, with their own reservations (§3.1).
- **Bounded interference:** Priority 7 and SR Class C, the only robotics traffic above SR Classes A and B, are shaped (by CBS, or by a bounded TAS window) and policed on ingress. This keeps the total reserved plus gated bandwidth within 75% of the port rate, and keeps SR Class A latency within Class A's 2 ms budget over all of the robot's trunk hops (§3.2). Priorities 5 and 4 are below SR Classes A and B. AVB media streams are not expected to traverse the narrow 100 Mb/s limb daisy-chains.
- **Robotics TSCF Streams Profile:** this profile's `JointCommandArray` and `JointStateArray` streams are control streams (`ACF_GPC`, `gpc_msg_id = 8C:1F:64:36:C0:08`) of the Robotics TSCF Streams Profile (`robotics_tscf.md`). IMUs, force/torque sensors, and tactile maps may use that profile's `ACF_SENSOR` sensor and event streams and its SR classes (this profile's §3.1).
- **Wireless and Lite profiles:** Robotics endpoints that connect over Wi-Fi (such as an untethered operator console or an auxiliary wireless sensor) follow the **AVB Wireless Profile** on the wireless hop. Auxiliary AVB media endpoints without a full TSN bridge may use the **AVB Lite Profile**, while closed-loop actuation remains on wired TSN links that meet Tier 1 or Tier 2.
- **EtherCAT devices:** drives and sensors on an EtherCAT segment may be attached through a gateway that is a zonal endpoint of this profile (Annex B). Annex C compares EtherCAT with this profile.
- **DDS-TSN:** DDS traffic without a reservation (such as ROS 2 over DDS) runs at priority 0 (§3.1). DDS applications that need reserved delivery between compute nodes may describe their streams with OMG DDS Extensions for Time Sensitive Networking (DDS-TSN) 1.0 and reserve them in SR Class A or B, either through MSRP (the fully distributed model of IEEE 802.1Q-2022 Clause 46) or through static bridge configuration, within the 75% port budget (§3.2). The DDS-TSN traffic specification supplies the MSRP TSpec: `max_bytes_per_sample` (plus the IP and UDP headers, when the stream runs over UDP/IP) sets `MaxFrameSize`, and `MaxIntervalFrames` is the largest number of frames, one per fragment, that the talker sends in any one class measurement interval. The talker tags each frame with the stream's VLAN and priority and sends it to the stream's group destination MAC address (§6.1), either directly over Ethernet (DDS-TSN Annex A) or over UDP/IP with the end station transforming the stream (DDS-TSN §8.3.2), because this profile does not require bridges to identify streams by their IP and UDP header fields. Like perception streams, these streams are kept off limb ports (§3.3). SR Class C and priority 7 remain dedicated to the streams of this profile and of the Robotics TSCF Streams Profile, and DDS-TSN defines no end-to-end integrity, so actuator commands and safety heartbeats stay on the frames defined in §4 and §5 (informative).

### 1.5 Draft Notes (informative)

Points open in this draft:

- Clause citations to IEEE 802.1AS have been verified against IEEE 802.1AS-2020; the clause numbers should be re-checked against IEEE 802.1AS-2025 once that document is available.
- IEEE P802.1ASds (a draft amendment for half-duplex and 10BASE-T1S timing) is in IEEE Standards Association ballot and is referenced only as optional forward guidance.
- IEEE 1722.1 AEM vendor control types for robotics-specific parameters (homing, calibration tables, per-joint gain and damping limits) will be allocated in a later revision from the control types reserved for tsLAN, `8C:1F:64:36:C1:00:00:00` to `8C:1F:64:36:C1:00:FF:FF`.

---

## 2. Time Synchronization

The AVB Core Profile specifies the two gPTP domains that this profile uses, and the rules for ports that carry them (AVB Core Profile, §2). Every device of this profile shall meet §2 of the AVB Core Profile. A device that takes part in stream reservation shall also meet its §3 and §4; a device whose streams are all statically provisioned (§6.1) need not run MRP. This section states how a robot uses the two domains and what its devices do when the Working Clock fails.

### 2.1 Working Clock and Universal Time Domains

- **Domain 1 (Working Clock, required for closed-loop actuation):** every bridge, controller, actuator and zonal endpoint shall implement the Working Clock domain of the AVB Core Profile (§2.4), and so shall a safety supervisor that is the Working Clock grandmaster. Its grandmaster is internal to the robot, typically the torso compute module or the torso TSN bridge. The Working Clock shall be the time base for motion-cycle grids, actuation execution timestamps, observation timestamps, and 802.1Qbv Gate Control Lists.
- **Working Clock in use:** the Working Clock is in use, in the sense of the AVB Core Profile's grandmaster rules (§2.4), while any actuator is armed or active. During that time the Working Clock shall never step, and its grandmaster shall keep to the rate limits of those rules.
- **Domain 0 (Universal Time / AVB Media Clock):** runs as the AVB Core Profile specifies (§2.3), on the PTP/TAI timescale with BTCA enabled (IEEE 802.1AS-2020 §5.4.1 f) 6)). Per IEEE 802.1AS-2020 §7.2.3, every time-aware system supports Domain 0.
  - Whenever any AVB media endpoint (Basic Audio, Basic Video, or Voice Assistant, for example) is present on the robot, **Domain 0 shall be active** with BTCA enabled so those endpoints synchronize normally.
  - External steps, slews, or grandmaster changes on Domain 0 shall not perturb Domain 1 (AVB Core Profile, §2.1).
  - Domain 0 may be left unused, with Domain 1 running alone, only on a standalone robot that has no AVB media endpoints and no external fleet synchronization.

### 2.2 External Port Configuration and Fast Lock

- **Port roles.** Domain 1 shall run with fixed port roles (AVB Core Profile, §2.4). On a robot, a port that faces downstream, toward limbs and perception pods, is a `TimeTransmitterPort`, and a port that faces upstream, toward the internal grandmaster, is a `TimeReceiverPort`.
- **External ports.** External service, tether, or docking ports shall not join Domain 1 as `TimeReceiverPort`; dynamic BTCA is permitted only on Domain 0.
- **Fast cold-boot lock (< 50 ms from link-up).** All bridges and endpoints shall support, on internal links, the fast start of the AVB Core Profile (§2.2), with an `initialLogPdelayReqInterval` of **`-5` (31.25 ms)**, and the Working Clock Sync intervals of the AVB Core Profile (§2.4), **`-7` (7.8125 ms)** and **`-6` (15.625 ms)**. With Sync every 7.8125 ms, full lock completes within 50 ms of link-up.
- **Steady state.** A robot's harness has fixed lengths, so once the initial Pdelay measurements have converged, a port may lengthen its Pdelay interval to at most 1 s or stop recomputing the link delay, as the AVB Core Profile allows (§2.2).

### 2.3 Clock Integrity, Holdover, and Redundancy

- Every actuator and zonal endpoint shall check each incoming Working Clock Sync update for plausibility before using it, with the default bounds of the AVB Core Profile (§2.4): single-Sync outliers exceeding 5 µs and rate ratios outside ±200 ppm are rejected.
- The holdover time of the AVB Core Profile (§2.4) is `max_clock_holdover_ns` (default 50,000,000 ns, or 50 ms), counted from the last valid Sync. A node shall enter **Clock Holdover** as that profile specifies, after `syncReceiptTimeout` Sync intervals without a valid Sync. While in **Clock Holdover**, the node shall set the `CLOCK_HOLDOVER` fault flag. If synchronization does not recover before `max_clock_holdover_ns` expires, the node shall set `CLOCK_LOST` and transition from `Active` or `CommandCoast` to `Damping` (or to `SafeTorqueOff` if it is `Armed`).
- Robots with dual compute modules or a redundant torso ring should run IEEE 802.1AS-2025 Hot Standby, and segments built on 10BASE-T1S multidrop Ethernet (such as dexterous hands or tactile strips) may use IEEE P802.1ASds once it is finalized, as the AVB Core Profile describes (§2.4).

---

## 3. Traffic Classes, VLANs, and Shaping

### 3.1 Priority and VLAN Allocation

IEEE 802.1Q-2022 Table 34-1 and Table 9-2 assign SR Class A to priority 3, SR Class B to priority 2, and the SR VLAN to VID 2 by default. This profile keeps those assignments, so that the AVB audio and video profiles work without modification, and adds SR Class C, defined in §5.1 of the Robotics TSCF Streams Profile, for robotics streams:

- **SR Class C (priority 6 by default):** shall carry control streams (`JointCommandArray`, `JointStateArray`), event streams (contact, slip, impact, and joint fault alerts), and sensor streams that feed a control loop.
- **SR Class B (priority 2), or SR Class A (priority 3) for a stream that needs the lower latency of Class A:** other sensor streams, alongside AVB media.
- **Priority 7:** `SafetyHeartbeat` and E-Stop / STO frames. Priority 7 is shaped and policed, but is not an SR class.
- **Priorities 5 and 4:** no robotics streams. These priorities stay unshaped, below SR Classes A and B. SR Classes D and E, which would shape event and sensor streams at these priorities, are deferred, as they are in the Robotics TSCF Streams Profile.

When bridges run MSRP, robotics streams shall share the SR VLAN (`SRclassVID`, VID 2 by default). When core robotics streams are statically configured without MSRP, bridges may isolate robotics control traffic on a separate **Robotics Control VLAN** (VID 3 by default, configurable per platform), using the same priorities.

Per IEEE 802.1Q-2022 §34.5 b) and Annex L.1 NOTE 2, an unshaped strict-priority class above a CBS class makes the `maxInterferenceSize` of the lower CBS class infinite and breaks that class's bandwidth guarantee. Therefore, **no unshaped strict-priority queue shall be permitted above priorities 2 and 3** on any port that carries AVB SR Class A or Class B streams. Priority 7 (Safety) is shaped with CBS and policed on ingress by PSFP on every port, including the port of the safety supervisor itself.

Bridges shall support the eight priorities of the table below and shall configure their Traffic Class Table (IEEE 802.1Q-2022 §12.6.3) and Transmission Selection Algorithm Table (IEEE 802.1Q-2022 §12.20.2) so that priority 7 and SR Class C have shaped queues above those of SR Classes A and B, while priorities 5 and 4 keep the unshaped queues that IEEE 802.1Q-2022 Table 34-1 assigns them, below SR Classes A and B:

| Priority | Traffic Class | Queue / Shaper Mechanism | With Frame Preemption | Workload |
|----------|---------------|--------------------------|-------------------|----------|
| **7** | Safety | CBS (small static idle slope) + PSFP | Express | `SafetyHeartbeat`, E-Stop / STO control frames (bounded burst) |
| **6** | SR Class C | CBS (802.1Qav) + PSFP, with TAS in Tier 2 | Express | Cyclic actuator command and telemetry streams (1 to 4 kHz); contact, slip, and joint fault events; tactile events; IMU and force/torque streams that feed a control loop |
| **3** | SR Class A | CBS (802.1Qav) | Preemptable | IEEE 802.1BA SR Class A media streams, and sensor streams that need Class A latency |
| **2** | SR Class B | CBS (802.1Qav) | Preemptable | Basic Audio (AAF), Basic Video (CVF/RVF), Voice Assistant streams, and other sensor streams |
| **5** | Unshaped | Strict, below SR Classes A and B | Preemptable | No robotics streams (SR Class D deferred) |
| **4** | Unshaped | Strict, below SR Classes A and B | Preemptable | No robotics streams (SR Class E deferred) |
| **0** | Best effort | Best effort (strict priority, below the shaped classes) | Preemptable | IEEE 1722.1 ATDECC (ADP, AECP, ACMP, `MEMORY_OBJECT` firmware), ROS 2 / Zenoh control, diagnostics |
| **1** | Background | Background (strict priority, below the shaped classes) | Preemptable | Bulk telemetry logging, non-ATDECC bulk file transfers |

From the highest queue down, the queues are the same as in the Robotics TSCF Streams Profile (§5.1 of that profile):

| Queue | Port with eight queues | Port with four queues |
|-------|------------------------|-----------------------|
| Highest | Priority 7 | Priority 7 and SR Class C (priority 6) |
| Second | SR Class C (priority 6) | SR Class A (priority 3) |
| Third | SR Class A (priority 3) | SR Class B (priority 2) |
| Fourth | SR Class B (priority 2) | Priorities 0, 1, 4, and 5 |
| Fifth | Priority 5 | |
| Sixth | Priority 4 | |
| Seventh | Priority 0 | |
| Lowest | Priority 1 | |

**Four queues.** A port with four queues, such as a port on a network controller with four transmit queues, shall place priority 7 in the SR Class C queue. On such a port, priority 7 traffic is policed on ingress (§3.3) and counted in the Class C idle slope. A port with more than four queues shall keep priorities 7 and 6 in separate queues.

On a four-queue port, a priority 7 frame waits behind any Class C frames already queued: about 20 µs for each 7-slot limb command at 100 Mb/s (§3.2), and, in Tier 2, where the Class C gate opens only during the Class C window, up to one `T_cycle`. Both delays stay well within `heartbeat_timeout_ns` (50 ms by default, §5.3) (informative).

**gPTP frames are untagged.** Per IEEE 802.1AS-2020 §11.3.3, frames carrying IEEE 802.1AS messages shall not carry a VLAN tag or a priority tag. They are link-local (destination MAC `01:80:C2:00:00:0E`, EtherType `0x88F7`) and therefore do not appear in the VLAN priority table above. Bridges shall map untagged gPTP frames internally to their highest transmit priority (the express queue on a port that uses Frame Preemption) and exempt them from the VLAN CBS idle-slope rule (gPTP frames do not consume the idle slope of priority 7).

A Sync and Follow_Up pair occupies about 198 octets on the wire per Sync interval per domain (~0.20 Mb/s per domain at `-7`), so even with Domain 0, Domain 1, and Domain 2 (Hot Standby) active, plus Pdelay exchanges, the total gPTP load on the wire stays under 0.7 Mb/s, and its interference with the CBS classes is negligible (informative).

### 3.2 Bandwidth Budgets and Latency Bounds

#### Shaper Bandwidth Provisioning

- CBS idle slopes for priority 7 and for the SR Class C reservations of core body streams shall be statically pre-configured on bridges at boot (as in IEEE 802.1DG and IEC/IEEE 60802), so that closed-loop control does not wait for dynamic reservations.
- SR Class A and Class B (priorities 3 and 2), including the robotics sensor streams they carry, obtain their idle slopes through MSRP reservations as specified in IEEE 802.1BA, or through static bridge configuration when MSRP is disabled.
- On any port that carries both robotics and AVB SR traffic, the sum of the idle slopes of priority 7 and SR Class C, any Tier 2 TAS exclusive-window duty cycle (`(W_ctrl + W_guard) / T_cycle`), and all SR Class A and B reservations shall not exceed **75% of the port transmit rate**.
- A Tier 2 bridge should support Frame Preemption (802.1Qbu / 802.3br) on its trunk and limb ports, with priorities 7 and 6 express and all other priorities preemptable. It conforms without it.
- On every Tier 2 port, `W_guard` shall be at least the wire time of the largest frame, or non-preemptable part of a frame, from another queue that can still be in transmission when the Class C window opens. Without Frame Preemption, this is the largest frame permitted in any other queue of the port: for 1,522 octets tagged, 12.34 µs at 1 Gb/s or 123.36 µs at 100 Mb/s, and for 560 octets tagged, 46.40 µs at 100 Mb/s.

#### AVB SR Class Coexistence Latency (IEEE 802.1Q-2022 Annex L.3)

Because priority 7 and SR Class C (priority 6) are above SR Class A (priority 3) and SR Class B (priority 2), each shall have a bounded maximum burst, enforced by CBS and PSFP (or by a bounded TAS window `W_ctrl` in Tier 2). Priorities 5 and 4 are below SR Classes A and B, so, like priorities 0 and 1, they add at most one lower-priority frame, which is counted in the bounds below:

- **Tier 1 (CBS on priority 7 and SR Class C) on a 1 Gb/s trunk:** Let `S_high` be the sum of the idle slopes of priority 7 and SR Class C (recommended cap `S_high <= 250 Mb/s`, 25% of 1 Gb/s), and let `B_high` be the sum of their maximum policed bursts. For a 32-DOF robot, `B_high` is 2,992 octets: up to 2 priority-7 frames (256 B), plus, in Class C, 4 limb commands (1,016 B), 4 events (600 B), and 4 control-loop sensors (1,120 B). Including one maximum-size lower-priority frame (`1,542` octets, with preamble and IFG), the worst-case per-hop interference with SR Class A, per IEEE 802.1Q-2022 Annex L.3, is:
  - `maxInterferenceSize` (lower + higher bursts) = `1,542 + 2,992 = 4,534` octets.
  - At the effective remaining rate of `1,000 - 250 = 750 Mb/s`, the worst-case per-hop queuing delay for SR Class A is `4,534 * 8 / 750,000,000 = 48.4 µs`, plus about 5 µs of internal bridge delay. Across a 3-hop robot trunk, the worst-case SR Class A latency is **under 0.2 ms**, well within the 2 ms Class A bound and the 50 ms Class B bound.
- **Tier 2 (TAS on SR Class C) on a 1 Gb/s trunk:** A protected Class C TAS window `W_ctrl`, plus a guard band `W_guard` (20 µs without preemption, about 1 µs with 802.1Qbu preemption), closes the lower queues once per cycle `T_cycle`. On a 2 kHz (500 µs) cycle with `W_ctrl = 100 µs` and `W_guard = 20 µs` (24% gate closure), each hop adds at most `120 µs` to SR Class A latency, plus the remaining priority 7 and Class C bursts (about 15 µs). This keeps the 3-hop trunk latency **under 0.5 ms** (still well within the 2 ms Class A bound), provided that `W_ctrl + W_guard`, plus the other shaped idle slopes, stays within the 75% port budget.

#### Tier 1 Robotics Closed-Loop Latency Bound

Without TAS or Frame Preemption, each Tier 1 store-and-forward bridge hop adds both the **own transmission time** of the control frame (`T_own_tx`) and the blocking time of **one maximum lower-priority interfering frame** (`T_blocking_max`), plus the internal switch forwarding latency (`T_sw`). Over `H` hops, the worst-case one-way delay is:

```text
T_oneway_max = H * (T_own_tx + T_blocking_max + T_sw)
```

For closed-loop actuation with cycle period `T_cycle`, the round-trip network delay, plus the controller compute time `T_solve` and the actuation safety margin `T_margin`, shall satisfy:

```text
T_up_max + T_solve + T_down_max + T_margin <= T_cycle
```

For Tier 1 limbs, sizing each command stream to the joints of one limb (for example, 5 to 8 slots rather than 60) is strongly recommended (informative):

- A **60-slot** command frame is 1,506 octets tagged (1,526 octets on the wire, including the 20 octets of preamble and IFG) and takes **122.08 µs per 100 Mb/s hop** (488 µs across 4 hops, before any blocking), so it cannot close a 2 kHz loop at 100 Mb/s.
- A **7-slot** limb command frame (212-octet AVTPDU, 234 octets tagged, 254 octets on the wire) takes **20.32 µs per 100 Mb/s hop** (2.03 µs at 1 Gb/s). A single-joint state frame on the return path (76-octet AVTPDU, 98 octets tagged, 118 octets on the wire) takes **9.44 µs per 100 Mb/s hop** (0.94 µs at 1 Gb/s).
- A full 1,522-octet tagged interfering frame (1,542 octets on the wire) adds **123.36 µs per 100 Mb/s hop** (12.34 µs at 1 Gb/s). To keep full IEEE 1722.1 ATDECC enumeration and `MEMORY_OBJECT` firmware transfers working on 100 Mb/s limb ports (IEEE 1722.1-2021 permits AEM descriptors up to 508 octets and `control_data_length` up to 524 octets, giving a maximum tagged AECPDU frame of 558 octets, or **578 octets on the wire**), capping non-control frames on 100 Mb/s limb ports to **560 octets tagged (580 octets on the wire)** cuts worst-case blocking to **46.40 µs per hop**.

Therefore, a Tier 1 network running 2 kHz (500 µs) loops shall satisfy the round-trip inequality above by doing at least one of the following:

- operating limb links at **1 Gb/s** (for 4 hops with 7-slot commands and full 1,522-octet interfering frames, `T_down_max ≈ 4 * (2.03 + 12.34 + 3) = 69.5 µs` one way, which leaves > 300 µs for return telemetry, `T_solve`, and margin), or
- on **100 Mb/s** limb links, sizing streams per limb (<= 8 slots), capping non-control frames on limb ports at 560 octets tagged (580 octets on the wire, `T_blocking_max = 46.40 µs`), and limiting limb depth so that `T_up_max + T_solve + T_down_max + T_margin <= T_cycle` (for example, with 2 hops, `T_down_max ≈ 2 * (20.32 + 46.40 + 5) = 143.4 µs` and `T_up_max ≈ 2 * (9.44 + 46.40 + 5) + 6 * 9.44 = 178.3 µs`, which leaves ~178 µs for `T_solve + T_margin`).

### 3.3 Ingress Policing and Fault Containment (PSFP)

Bridges shall enforce IEEE 802.1Qci Per-Stream Filtering and Policing (PSFP), or equivalent hardware filters for ingress rate, priority, and MTU, on every port, including the controller and safety supervisor ports:

- High-bandwidth perception streams (such as head camera and LiDAR streams in SR Class A or B) shall be filtered by VLAN and multicast forwarding rules so that they are never forwarded onto limb actuator ports.
- Priority 7 traffic (`SafetyHeartbeat` and immediate E-Stop / STO frames) shall be policed on ingress to its provisioned maximum frame size (<= 128 octets), to a committed rate matching the configured heartbeat rate (from 100 Hz up to the control loop rate), and to a **burst allowance of at least 2 frames per heartbeat interval** (256 octets), so that an immediate E-Stop frame sent between periodic heartbeats is never dropped at the supervisor's port, while interference with the lower CBS classes stays strictly bounded.
- No limb or peripheral port shall be permitted to inject priority 6 or 7 traffic exceeding its provisioned frame size and rate.

---

## 4. Layer-2 Transport Framing

### 4.1 IEEE 1722 Encapsulation

All robotics control, telemetry, and safety heartbeat frames shall be transported as IEEE 1722-2016 AVTPDUs (EtherType `0x22F0`) carrying an `ACF_GPC` message (`acf_msg_type = 0x05`, IEEE 1722-2016 Clause 9.4.7).

- **Cyclic commands (`JointCommandArray`):** shall use **TSCF** (`subtype = 0x05`, 24-octet common stream header) with `sv = 1` and `tv = 1`. The 32-bit `avtp_timestamp` field shall carry the **Execution Time (`t_exec`)** in Working Clock nanoseconds modulo 2^32: the instant at which the listening actuators latch the command into their local control loops. This is an AVTP presentation time as defined in IEEE 1722-2016 §4.3.2.
- **Cyclic telemetry (`JointStateArray`):** shall use **TSCF** (`subtype = 0x05`, `sv = 1`, `tv = 1`) for all streams that are described and connected through IEEE 1722.1 ATDECC, because IEEE 1722-2016 Annex I defines no stream format for NTSCF. Statically provisioned telemetry links that are not enumerated through ATDECC may instead use **NTSCF** (`subtype = 0x82`, 12-octet alternative header, `sv = 1`).
  - In IEEE 1722-2016 §4.4.4 and §9.3.1.1, `avtp_timestamp` is a future presentation time, not a past sample time. To respect this, a Talker sending telemetry in **TSCF** shall set `avtp_timestamp` to `(reference_obs_ns + max_transit_time_ns) mod 2^32` (with `tv = 1`), which indicates when the sample is guaranteed to be available at the controller.
  - Both TSCF and NTSCF telemetry payloads shall carry an explicit 64-bit `reference_obs_ns` field inside the robotics payload header (§4.3.3), so that observation timing is unambiguous and identical in both encapsulations.
- **Safety heartbeats (`SafetyHeartbeat`):** shall use **TSCF** (`tv = 1`, `avtp_timestamp = (tx_time_ns + max_transit_time_ns) mod 2^32`) when described through ATDECC, and may use **NTSCF** (`subtype = 0x82`) on statically provisioned links.
- Multiple ACF messages (such as `ACF_CAN`, `ACF_SERIAL`, `ACF_PARALLEL`, `ACF_SENSOR`, and `ACF_GPC`) may be concatenated in a single Ethernet frame, as specified in IEEE 1722-2016 §9.4.1.

### 4.2 Protocol Identifier (`gpc_msg_id`)

Every robotics `ACF_GPC` message shall use the same 48-bit `gpc_msg_id`, `8C:1F:64:36:C0:08` (sent on the wire as `8C 1F 64 36 C0 08`), allocated from the range `8C:1F:64:36:C0:00` to `8C:1F:64:36:C0:FF`, which Scramble Tools has reserved for tsLAN, and shall pair it with a 1-octet `message_kind` in the robotics cycle header.

### 4.3 Payload Layouts

All multi-octet integer fields shall be **big-endian** (network byte order). All floating-point fields (`float32`) shall be **IEEE 754 binary32, big-endian**. Actuators shall reject any command slot containing a `NaN` or infinite floating-point value. Every robotics `ACF_GPC` payload is a multiple of 4 octets long (quadlet-aligned) and ends with a 4-octet CRC-32C trailer (§5.1).

#### 4.3.1 Common Robotics Cycle Header (8 octets)

| Offset | Octets | Field | Type | Description |
|--------|--------|-------|------|-------------|
| 0 | 4 | `cycle_counter` | uint32 | Monotonic cycle counter, incremented by 1 every cycle (wraps after 24.8 days at 2 kHz) |
| 4 | 1 | `message_kind` | uint8 | `0x01` JointCommandArray, `0x02` JointStateArray, `0x03` SafetyHeartbeat |
| 5 | 1 | `slot_count` | uint8 | Number of 24-octet slots following the header (0 to 60 for commands and states; 0 for heartbeats) |
| 6 | 2 | `system_flags` | uint16 | Bit 0: `ARMED`, Bit 1: `ACTIVE`, Bit 2: `SOFT_ESTOP`, Bit 3: `HARD_STO_REQUEST`, Bit 4: `CLOCK_HOLDOVER`, Bits 5 to 15: reserved (shall be set to 0) |

#### 4.3.2 `JointCommandArray` (`message_kind = 0x01`)

A `JointCommandArray` consists of the 8-octet Cycle Header, followed by `slot_count` consecutive 24-octet `JointCommand` slots (indexed by `slot_index` from 0 through `slot_count - 1`), followed by the 4-octet CRC-32C trailer. The maximum `slot_count` in one 1,500-octet Ethernet payload is 60 (24 TSCF + 8 ACF_GPC + 8 Cycle Header + 1,440 slots + 4 CRC = 1,484 octets).

Each 24-octet `JointCommand` slot has the following layout:

| Offset | Octets | Field | Type | Units / Encoding |
|--------|--------|-------|------|------------------|
| 0 | 4 | `position_rad` | float32 | Target joint angle, radians |
| 4 | 4 | `velocity_rad_s` | float32 | Target angular velocity, rad/s |
| 8 | 4 | `torque_ff_nm` | float32 | Feedforward torque, N*m |
| 12 | 4 | `kp` | float32 | Position stiffness gain, N*m/rad |
| 16 | 4 | `kd` | float32 | Velocity damping gain, N*m*s/rad |
| 20 | 1 | `command_mode` | uint8 | `0` Disabled, `1` Damping, `2` Impedance (PD+FF), `3` Torque, `4` Position, `5` Velocity, `6` to `255` reserved |
| 21 | 1 | `command_flags` | uint8 | Bit 0: `BRAKE_RELEASE_REQUEST`, Bit 1: `CLEAR_FAULT_REQUEST`, Bits 2 to 7: reserved (shall be set to 0) |
| 22 | 2 | `max_torque_q12_4` | uint16 | Torque clamp in unsigned Q12.4 N*m (1/16 N*m per LSB, 0.0000 to 4,095.9375 N*m) |

#### 4.3.3 `JointStateArray` (`message_kind = 0x02`)

A `JointStateArray` consists of the 8-octet Cycle Header, an 8-octet `reference_obs_ns` field, `slot_count` consecutive 24-octet `JointState` slots (indexed by `slot_index` from 0 through `slot_count - 1`), and the 4-octet CRC-32C trailer. The maximum `slot_count` in one 1,500-octet Ethernet payload is 60 (24 TSCF + 8 ACF_GPC + 8 Cycle Header + 8 `reference_obs_ns` + 1,440 slots + 4 CRC = 1,492 octets).

| Offset | Octets | Field | Type | Description |
|--------|--------|-------|------|-------------|
| 8 | 8 | `reference_obs_ns` | uint64 | Working Clock observation timestamp in nanoseconds (the exact latch instant for single-joint frames, or the nominal cycle latch instant for aggregated frames) |

Each 24-octet `JointState` slot begins at offset `16 + slot_index * 24`:

| Offset | Octets | Field | Type | Units / Encoding |
|--------|--------|-------|------|------------------|
| 0 | 4 | `position_rad` | float32 | Measured joint angle, radians |
| 4 | 4 | `velocity_rad_s` | float32 | Measured angular velocity, rad/s |
| 8 | 4 | `torque_meas_nm` | float32 | Measured or estimated torque, N*m |
| 12 | 2 | `temp_c_ddeg` | int16 | Winding or driver temperature in tenths of a degree Celsius (0.1 deg C/LSB, -3,276.8 to +3,276.7 deg C, covering Class F 155 deg C and Class H 180 deg C windings) |
| 14 | 2 | `bus_voltage_cv` | uint16 | Local DC bus voltage in centivolts (10 mV/LSB, 0.00 to 655.35 V) |
| 16 | 2 | `fault_flags` | uint16 | Fault bitmask (see the table below) |
| 18 | 2 | `status_flags` | uint16 | Actuator FSM state and status bits (see the table below) |
| 20 | 4 | `obs_offset_ns` | int32 | Signed offset in nanoseconds from `reference_obs_ns` to this joint's actual encoder latch instant |

**`fault_flags` bit assignments (16-bit bitmask):**

| Bit | Mask | Name | Meaning |
|-----|------|------|---------|
| 0 | `0x0001` | `CRC_ERROR` | One or more frames failed E2E CRC-32C verification |
| 1 | `0x0002` | `SEQUENCE_SKIP` | Cycle counter skipped, repeated, or moved backward |
| 2 | `0x0004` | `DEADLINE_MISS` | Command `t_exec` fell outside the allowed deadline window |
| 3 | `0x0008` | `WATCHDOG_TIMEOUT` | Command or heartbeat silence exceeded the allowed limit |
| 4 | `0x0010` | `CLOCK_HOLDOVER` | Working Clock is in holdover on the local oscillator |
| 5 | `0x0020` | `CLOCK_LOST` | Working Clock holdover expired |
| 6 | `0x0040` | `SOFT_ESTOP` | Soft e-stop active |
| 7 | `0x0080` | `HARD_STO` | Hardware STO or `HARD_STO_REQUEST` active |
| 8 | `0x0100` | `OVERTEMP` | Thermal limit exceeded |
| 9 | `0x0200` | `OVERCURRENT` | Phase or bus overcurrent protection tripped |
| 10 | `0x0400` | `BUS_VOLTAGE` | DC bus undervoltage or regenerative overvoltage trip |
| 11 | `0x0800` | `JOINT_UNREACHABLE` | The endpoint has lost contact with the device that drives this joint |
| 12 to 15 | `0xF000` | Reserved | Shall be set to 0 on transmit and ignored on receive |

**Unreachable joint.** A zonal endpoint may report a joint that a separate device drives, and that it reaches over a local bus. When the endpoint loses contact with that device, it shall set `JOINT_UNREACHABLE` in the joint's slot and shall report the joint's `safety_state` as SafeTorqueOff. SafeTorqueOff then means only that the endpoint commands no torque, because the endpoint cannot know the true state of the joint. While the flag is set, the measured fields of the slot (`position_rad`, `velocity_rad_s`, `torque_meas_nm`, `temp_c_ddeg`, `bus_voltage_cv` and `obs_offset_ns`) are not valid, and a receiver shall not use them. The endpoint shall keep the flag set, and the joint in SafeTorqueOff, until it reaches the device again and the fault is cleared as §5.4 specifies for leaving SafeTorqueOff. An endpoint that drives its joint itself shall not set this flag.

**`status_flags` bit assignments (16-bit field):**

| Bits | Mask | Name | Values / Meaning |
|------|------|------|------------------|
| 0 to 3 | `0x000F` | `safety_state` | `0` Init, `1` Armed, `2` Active, `3` CommandCoast, `4` Damping, `5` SafeTorqueOff, `6` to `15` reserved |
| 4 | `0x0010` | `HOMED` | 1 when the encoder index or homing reference is established |
| 5 | `0x0020` | `BRAKE_ENGAGED` | 1 when the mechanical holding brake is engaged |
| 6 | `0x0040` | `CALIBRATION_VALID` | 1 when motor and sensor calibration data are valid |
| 7 to 15 | `0xFF80` | Reserved | Shall be set to 0 on transmit and ignored on receive |

#### 4.3.4 `SafetyHeartbeat` (`message_kind = 0x03`)

A `SafetyHeartbeat` consists of the 8-octet Cycle Header (`slot_count = 0`), an 8-octet heartbeat body, and the 4-octet CRC-32C trailer (20 octets in total inside the `ACF_GPC` message):

| Offset | Octets | Field | Type | Description |
|--------|--------|-------|------|-------------|
| 8 | 4 | `supervisor_epoch` | uint32 | Monotonic boot or session identifier generated by the safety supervisor |
| 12 | 2 | `active_group_mask` | uint16 | Bit `N` (mask `1 << N`, `N` from 0 to 15) shall be 1 when logical safety group `N` is permitted to energize torque, and 0 otherwise |
| 14 | 2 | `estop_reason` | uint16 | Fault or e-stop reason code; shall be one of the codes in the table below |

**`estop_reason` codes:**

| Code | Name | Meaning |
|------|------|---------|
| `0x0000` | `NOMINAL` | No e-stop active |
| `0x0001` | `OPERATOR_SOFT_ESTOP` | Operator or host requested a soft stop |
| `0x0002` | `HARDWARE_STO_OPEN` | Physical e-stop button or hardware STO loop opened |
| `0x0003` | `CONTROLLER_WATCHDOG` | Controller detected missing joint telemetry or a compute overrun |
| `0x0004` | `JOINT_HARDWARE_FAULT` | A joint reported a critical thermal, current, or voltage fault |
| `0x0005` | `CLOCK_INTEGRITY_FAULT` | Loss of the Working Clock, or an outlier integrity failure |
| `0x0006` | `POWER_BMS_FAULT` | Battery or power rail fault |
| `0x0007` | `SAFETY_BOUNDARY_FAULT` | Kinematic, torque, or workspace safety envelope exceeded |
| `0x0008` to `0x7FFF` | Reserved | Reserved for future profile revisions |
| `0x8000` to `0xFFFF` | Vendor-specific | Platform-specific cause codes |

**`SafetyHeartbeat` operation:**

- The safety supervisor shall transmit `SafetyHeartbeat` frames periodically on priority 7, at **100 Hz** (10 ms period) or faster (up to the control loop rate). Upon an emergency stop, it may also transmit an immediate, asynchronous `SafetyHeartbeat` with a non-zero `estop_reason` or a cleared group bit (within the 2-frame burst budget of §3.3).
- The safety supervisor shall persist `supervisor_epoch` in non-volatile storage (or derive it from a strictly monotonic boot counter) and increment it on every boot or restart, so that a restarted supervisor always presents an epoch strictly newer than any previously accepted value.
- A robot-wide `SafetyHeartbeat` stream shall use the broadcast sentinel **`group_id = 0xFFFF`** when deriving its E2E `data_id` (§5.1), so that every endpoint computes the same `data_id`, while each endpoint inspects its own group's bit (`1 << group_id`) in `active_group_mask`. (A platform that chooses separate heartbeat streams per group derives the `data_id` of each stream from that group's `group_id`.)
- If no valid E2E heartbeat arrives within `heartbeat_timeout_ns` (default 50,000,000 ns, 50 ms), if the bit for the node's `group_id` is cleared, or if `estop_reason` is non-zero, a node in `Active` or `CommandCoast` shall transition immediately to `Damping` (or immediately to `SafeTorqueOff`, if `HARD_STO_REQUEST` is set or `estop_reason` is `0x0002`).

---

## 5. End-to-End Black-Channel Integrity and Safety State Machine

### 5.1 Castagnoli CRC-32C, `data_id`, and Protected Header Fields

Following the black-channel principle (IEC 61784-3, informative), the Ethernet physical layer, bridges, and host stacks are treated as an untrusted transport. Every robotics `ACF_GPC` payload shall end with a 4-octet **CRC-32C (Castagnoli)** trailer:

- **CRC parameters:** generator polynomial `0x1EDC6F41` (Koopman notation `0x8F6E37A0`, reflected `0x82F63B78`), initial value `0xFFFFFFFF`, reflected input and output, final XOR `0xFFFFFFFF`. The check value for ASCII `"123456789"` is `0xE3069283`.
- **Exact `data_id` derivation:** Every stream shall be bound to a 32-bit `data_id`, derived by computing the standard CRC-32C over an 11-octet big-endian buffer:
  - Octets 0 to 7: `stream_id` (64-bit unsigned integer, big-endian)
  - Octet 8: `direction` (`0x01` Command, `0x02` State, `0x03` Heartbeat)
  - Octets 9 to 10: `group_id` (16-bit unsigned integer, big-endian; `0xFFFF` for a robot-wide `SafetyHeartbeat` stream)
- **Protected bytes and frame CRC calculation:** To protect `t_exec` (`avtp_timestamp`) and `gpc_msg_id` under the black-channel assumption without adding octets on the wire, the CRC-32C shall be computed over the concatenation of:
  1. `data_id` (4 octets, big-endian; implicit, not transmitted on the wire),
  2. `gpc_msg_id` (6 octets, as carried in the `ACF_GPC` header),
  3. `avtp_timestamp` (4 octets, big-endian, as carried in the TSCF header; `0x00000000` when encapsulated in NTSCF),
  4. the robotics payload bytes from offset 0 (the Cycle Header) through the last octet before the 4-octet CRC trailer.

  The resulting 32-bit CRC shall be appended in big-endian order as the final 4 octets of the `ACF_GPC` payload. Any corruption of `t_exec`, `gpc_msg_id`, or payload data, and any misrouting to the wrong stream or `group_id`, fails CRC verification immediately.

- **Hamming distance and slot count:** CRC-32C is independent of Ethernet's IEEE CRC-32 (`0x04C11DB7`) and is hardware-accelerated on x86, ARMv8, and RISC-V. According to Koopman's 32-bit CRC tables (which measure length in **data bits**, excluding the 32-bit CRC), CRC-32C guarantees:
  - **Hamming Distance 6** (detecting all 1-to-5-bit errors) up to **5,243 data bits** (655 octets), which covers up to **26 joint slots** per frame (`14` header/implicit octets + `8` Cycle Header + `8` `reference_obs_ns` + `26 * 24` slots = `654` octets = `5,232` data bits).
  - **Hamming Distance 4** (detecting all 1-to-3-bit errors and all odd-weight errors) up to **2,147,483,615 data bits**, covering **27 to 60 slots** (up to `1,470` octets = `11,760` data bits for a 60-slot `JointStateArray`).
  - This profile permits frames carrying 27 to 60 slots, with HD = 4. Limb-sized frames of 26 or fewer slots are recommended, both to retain HD = 6 and to minimize store-and-forward latency (§3.2).

### 5.2 Verification and Sequence / Epoch Restart Rules

#### Command Acceptance (`JointCommandArray`)

Before accepting a command frame, an actuator shall verify:

1. The E2E CRC-32C computed over `data_id || gpc_msg_id || avtp_timestamp || payload` matches (§5.1).
2. `stream_id` matches the node's configured command stream.
3. `avtp_timestamp` (`t_exec`) is valid (`tv = 1`) and lies within `[-max_lateness_ns, +max_exec_horizon_ns]` relative to the local Working Clock time modulo 2^32, compared as a signed 32-bit difference. Frames outside this window shall be rejected with `DEADLINE_MISS`.
4. **Sequence check and restart rule:**
   - While in **`Init`**, the first valid command frame shall establish the baseline `last_accepted_counter` (any starting value is accepted).
   - While in **`Armed`**, **`Active`**, or **`CommandCoast`**, `cycle_counter` shall advance monotonically (`(received - last_accepted) mod 2^32` between `1` and `2^31 - 1`). Duplicate and backward values shall be rejected with `SEQUENCE_SKIP`. A gap greater than 1 shall set `SEQUENCE_SKIP`.
   - **Armed timeout:** While in **`Armed`** (torque disabled), if no accepted command frame arrives for `max_missed_cycles + 1` consecutive cycle periods, the actuator shall automatically return to **`Init`** and clear `last_accepted_counter`. As a result, if a controller restarts while the actuators are `Armed`, the rejected backward frames do not block the actuators indefinitely: once the timeout expires, the actuators return to `Init` and accept the new sequence from the restarted controller.
   - **Damping and SafeTorqueOff:** While in **`Damping`**, commands shall not re-energize torque, and the actuator shall complete its damping interval and then enter `SafeTorqueOff`. While in **`SafeTorqueOff`**, the actuator shall accept a command frame regardless of its `cycle_counter` if all of the following hold: the frame passes checks 1 to 3 above, which show that it is intact, meant for this node, and fresh; it carries `CLEAR_FAULT_REQUEST` in `command_flags`, and `ACTIVE = 0`, `SOFT_ESTOP = 0`, and `HARD_STO_REQUEST = 0` in `system_flags`; and no local hardware fault remains latched. On accepting that frame, the actuator shall clear its latched faults, reset `last_accepted_counter` to the frame's `cycle_counter`, and transition to **`Init`** (or directly to **`Armed`** if `ARMED = 1` and the Working Clock is locked).
5. All `float32` fields in the slot at the node's `slot_index` are finite (neither `NaN` nor infinite).

#### Heartbeat Acceptance (`SafetyHeartbeat`)

Before accepting a heartbeat frame, an actuator or zonal endpoint shall verify:

1. The E2E CRC-32C matches when computed with the heartbeat stream's `data_id` (`group_id = 0xFFFF` for robot-wide heartbeats), `gpc_msg_id`, and `avtp_timestamp` (or `0x00000000` for NTSCF).
2. `stream_id` matches the node's configured heartbeat stream.
3. **Epoch and counter check:**
   - If no heartbeat has been accepted since `Init`, the node shall accept any `supervisor_epoch` and `cycle_counter` as the baseline.
   - If `supervisor_epoch` equals the last accepted epoch, `cycle_counter` shall advance monotonically (by `1` to `2^31 - 1`, mod 2^32). Duplicate or backward counters shall be rejected with `SEQUENCE_SKIP`.
   - If `supervisor_epoch` advances (`(received - last) mod 2^32` between `1` and `2^31 - 1`), which indicates that the supervisor has restarted, the node shall reset the heartbeat `cycle_counter` baseline to the received counter. If the actuator is currently `Active` or `CommandCoast`, it shall treat this mid-operation supervisor restart as a fault and transition immediately to `Damping`. Older epochs shall be rejected.

### 5.3 Default Safety Parameters

Implementations shall support configuring these parameters per joint or per group, with the following defaults when a parameter is not specified:

| Parameter | Default | Meaning |
|-----------|---------|---------|
| `max_missed_cycles` | 3 cycles | Consecutive missed command cycles allowed in `CommandCoast` before entering `Damping` |
| `damping_duration_ns` | 50,000,000 ns (50 ms) | Time spent in passive viscous `Damping` before entering `SafeTorqueOff` |
| `damping_kd` | Platform-configured (`0.0` N*m*s/rad if not configured) | Local viscous damping gain used in `Damping`. It shall be persisted per joint, to suit the joint's inertia and gearing, and shall be readable through ATDECC |
| `damping_max_torque` | Platform-configured (`0.0` N*m if not configured) | Torque clamp during `Damping`. It shall be persisted per joint. If it is left unconfigured at zero, the joint falls back safely to a zero-torque coast into `SafeTorqueOff` |
| `max_lateness_ns` | 0 ns (strict); 50,000 ns (relaxed) | Maximum allowed amount by which `t_exec` lies in the past; 0 ns rejects any late frame |
| `max_exec_horizon_ns` | `2 * T_cycle` | Maximum allowed amount by which `t_exec` lies in the future |
| `max_clock_holdover_ns` | 50,000,000 ns (50 ms) | Maximum Working Clock holdover time before a `CLOCK_LOST` fault |
| `heartbeat_timeout_ns` | 50,000,000 ns (50 ms) | Maximum silence from the safety supervisor before entering `Damping` |

### 5.4 Deterministic Actuator Safety State Machine

```text
Init -> Armed -> Active -> CommandCoast (<= max_missed_cycles) -> Damping (damping_duration_ns) -> SafeTorqueOff
```

- **Init (0):** the power-on state, before the Working Clock locks and before the first valid E2E command. Torque output shall be disabled, and any starting `cycle_counter` is accepted.
- **Armed (1):** the Working Clock is locked, and valid E2E commands are arriving with `ARMED` set (and `ACTIVE` clear). Torque shall be disabled. If `ARMED` is cleared, or if the time without an accepted command exceeds `max_missed_cycles + 1` periods, the actuator shall return to `Init` and reset `last_accepted_counter`.
- **Active (2):** `ARMED` and `ACTIVE` are set, and the safety heartbeat is valid with the node's `group_id` enabled. The actuator shall latch each command into its local control loop at the command's `t_exec`.
- **CommandCoast (3):** one or more command cycles have been missed (up to `max_missed_cycles`). The actuator shall hold its last valid safe setpoint. Receiving a valid command returns the actuator directly to `Active`.
- **Damping (4):** entered immediately when `max_missed_cycles` is exceeded, or on `SOFT_ESTOP`, heartbeat loss, a group disable, a mid-operation `supervisor_epoch` change, or `CLOCK_LOST`, from an energized state. The actuator shall apply local passive viscous damping (`torque = -damping_kd * velocity`, clamped to `damping_max_torque`) for `damping_duration_ns`, and shall then transition to `SafeTorqueOff`.
- **SafeTorqueOff (5):** torque outputs shall be disabled, and the mechanical brake, if fitted, shall be engaged. The actuator shall enter this state immediately on `HARD_STO_REQUEST`, `estop_reason = 0x0002`, a break in the hardware STO line, or a critical local hardware fault. Leaving `SafeTorqueOff` requires either a fault clear, issued locally or through ATDECC, or an E2E command that passes checks 1 to 3 of §5.2 and carries `CLEAR_FAULT_REQUEST` (with `ACTIVE = 0`, `SOFT_ESTOP = 0`, `HARD_STO_REQUEST = 0`, and local hardware faults cleared), as specified in §5.2.

**Functional safety and residual error rate note (informative).** Conformance to this profile's wire format, CRC-32C checks, and actuator state machine does not by itself make a robot functionally safe. Any Safety Integrity Level (IEC 61508) or Performance Level (ISO 13849) claim requires a complete system safety case, certified safety logic, and an independent hardware Safe Torque Off path. Under IEC 61784-3, the residual rate of undetected errors scales with the message rate. At cyclic update rates of 1 to 4 kHz, a safety case targeting SIL 3 should evaluate whether a single 32-bit CRC meets its budget for the probability of dangerous failure per hour (`PFH`), or whether additional mitigation (such as dual-channel comparison or wider authentication) is required.

---

## 6. Discovery, Configuration, and Fast Boot

### 6.1 Stream Addressing, Slot Binding, and Fast Boot

- **`slot_index`:** the zero-based position (`0` to `slot_count - 1`) of an actuator's 24-octet slot inside a packed `JointCommandArray` or `JointStateArray` payload. Each actuator shall read only the slot at its assigned `slot_index` in its limb's multicast command stream.
- **Multicast MAC addresses:**
  - Core pre-bound on-body streams shall use **statically provisioned locally administered multicast MAC addresses** (configured alongside `stream_id`, `group_id`, `slot_index`, and bridge static FDB / PSFP entries), so that core locomotion and actuation lock and begin running within 200 ms of power-on, without waiting for MAAP acquisition or MSRP convergence.
  - Dynamically attached or hot-swappable peripherals (such as interchangeable grippers or tool heads) shall acquire stream multicast addresses using **MAAP** (IEEE 1722-2016 Annex B). Because MAAP addresses must be defended after every restart, endpoints shall not reuse persisted MAAP addresses without first re-acquiring or defending them on link-up.

### 6.2 IEEE 1722.1 ATDECC Role

Every zonal endpoint, smart actuator, and modular end-effector shall run an IEEE 1722.1-2021 Entity on priority 0 (best effort):

- **ADP:** advertises `entity_id` and `entity_model_id`, for verifying the topology and detecting hot-swapped tools.
- **AEM descriptors:** `STREAM_INPUT` and `STREAM_OUTPUT` descriptors declare cyclic robotics streams using the TSCF stream format of IEEE 1722-2016 Annex I.2.7 (`t0v = 1`, `type_0 = ACF_GPC`), `SENSOR_CLUSTER` descriptors with the vendor format `format_eui48 = 8C:1F:64:36:C0:08`, and `SENSOR_MAP` descriptors with `mapping_stream_signal = 0`, as in §7 of the Robotics TSCF Streams Profile. `CONTROL` descriptors expose non-real-time parameters (homing, calibration offsets, gain limits, `damping_kd`, `damping_max_torque`, fault reset, and brake control). `MEMORY_OBJECT` descriptors store read-only kinematic/URDF metadata, calibration tables, and OTA firmware update images.
- **AECP unsolicited notifications:** endpoints report thermal warnings, fault flag transitions, and safety state changes asynchronously to registered ATDECC controllers.

---

## 7. Conformance

In the Status column, M is mandatory, R is recommended and O is optional.

| ID | Requirement | Status | Reference |
|----|-------------|--------|-----------|
| | **All Devices** | | |
| ROBO-19 | Declares its conformance tier, Tier 1 or Tier 2 | M | §1.2 |
| | **Bridge** | | |
| ROBO-01 | Relays IEEE 802.1AS Domain 1 (Working Clock) as the AVB Core Profile specifies (§2.2, §2.4), with fixed port roles, support for `initialLogPdelayReqInterval = -5` and `initialLogSyncInterval` of `-7` and `-6`, and a steady-state Pdelay interval of at most 1 s | M | §2.1, §2.2 |
| ROBO-02 | When it is the Working Clock grandmaster, keeps to the grandmaster rules of the AVB Core Profile (§2.4) while any actuator is armed or active | M | §2.1 |
| ROBO-03 | Runs IEEE 802.1AS Domain 0 with BTCA active whenever AVB media endpoints are present | M | §2.1 |
| ROBO-04 | Transmits and receives gPTP frames untagged, at the highest internal priority (express on a port that uses Frame Preemption) | M | §3.1 |
| ROBO-05 | Supports 8 priorities, preserves priorities 3 and 2 for SR Classes A and B, supports SR Class C at priority 6, places no unshaped strict-priority queue above priorities 2 and 3, maps priorities to queues as §3.1 specifies for ports with eight and with four queues, and carries robotics control traffic in SR Class C, on VID 2 or on the Robotics Control VLAN (VID 3) | M | §3.1 |
| ROBO-06 | Configures static CBS idle slopes for priority 7 and for the SR Class C reservations of core body streams, keeps the total shaped plus gated bandwidth within 75% of the port rate, and enforces either the Tier 1 store-and-forward cycle bounds or Tier 2 TAS with a guard band sized as §3.2 specifies | M | §1.2, §3.2 |
| ROBO-31 | In Tier 2, supports Frame Preemption (802.1Qbu / 802.3br) on its trunk and limb ports, with priorities 7 and 6 express and all other priorities preemptable | R | §1.2, §3.2 |
| ROBO-07 | Enforces PSFP (802.1Qci) or equivalent ingress policing on every port, including the controller and safety supervisor ports, and isolates perception streams from limb ports | M | §3.3 |
| ROBO-20 | Does not let an external service, tether, or docking port join Domain 1 as a `TimeReceiverPort` | M | §2.2 |
| | **Controller and Safety Supervisor** | | |
| ROBO-08 | When it is the Working Clock grandmaster, keeps to the grandmaster rules of the AVB Core Profile (§2.4) while any actuator is armed or active | M | §2.1 |
| ROBO-09 | Paces `JointCommandArray` TSCF frames by the Domain 1 Working Clock, with `t_exec` in `avtp_timestamp` and `gpc_msg_id = 8C:1F:64:36:C0:08` | M | §2.1, §4.1, §4.2 |
| ROBO-10 | Computes and verifies CRC-32C over `data_id \|\| gpc_msg_id \|\| avtp_timestamp \|\| payload` on all robotics frames | M | §5.1 |
| ROBO-11 | Emits `SafetyHeartbeat` frames at 100 Hz or faster on priority 7, with `group_id = 0xFFFF` (for robot-wide streams), a persisted monotonic `supervisor_epoch`, `active_group_mask`, and `estop_reason` codes | M | §4.3.4, §5.1 |
| ROBO-12 | Uses statically provisioned multicast MAC addresses for fast-boot core streams and MAAP for dynamically bound tools | M | §6.1 |
| ROBO-21 | When it is a controller, implements the Domain 1 Working Clock as the AVB Core Profile specifies (§2.2, §2.4), with support for `initialLogPdelayReqInterval = -5` and `initialLogSyncInterval` of `-7` and `-6` | M | §2.1, §2.2 |
| ROBO-22 | Sends `SafetyHeartbeat` as an `ACF_GPC` message with `gpc_msg_id = 8C:1F:64:36:C0:08`, in TSCF with `tv = 1` and `avtp_timestamp = (tx_time_ns + max_transit_time_ns) mod 2^32` when the stream is described through ATDECC | M | §4.1, §4.2 |
| ROBO-23 | Encodes multi-octet integer fields big-endian and `float32` fields as IEEE 754 binary32, big-endian, sets the reserved bits of `system_flags` and `command_flags` to 0, and ignores the reserved bits of `fault_flags` and `status_flags` | M | §4.3 |
| ROBO-30 | Does not use the measured fields of a `JointState` slot that has `JOINT_UNREACHABLE` set | M | §4.3.3 |
| | **Actuator and Zonal Endpoint** | | |
| ROBO-13 | Synchronizes to the Domain 1 Working Clock as the AVB Core Profile specifies (§2.2, §2.4), with support for `initialLogPdelayReqInterval = -5` and `initialLogSyncInterval` of `-7` and `-6`, a steady-state Pdelay interval of at most 1 s, outlier filtering, and `max_clock_holdover_ns` enforcement | M | §2.1 to §2.3 |
| ROBO-14 | Decodes `JointCommandArray` at its configured `slot_index`, checking the CRC-32C (covering `data_id`, `gpc_msg_id`, and `t_exec`), the `t_exec` window, a monotonic `cycle_counter` with the §5.2 restart rules, and finite floats | M | §4.3.2, §5.1, §5.2 |
| ROBO-15 | Validates `SafetyHeartbeat` frames (CRC-32C, `supervisor_epoch`, counter, group bit, and `heartbeat_timeout_ns`) | M | §4.3.4, §5.2 |
| ROBO-16 | Implements the 6-state safety FSM (`Init`, `Armed`, `Active`, `CommandCoast`, `Damping`, `SafeTorqueOff`) with `damping_kd` and `damping_max_torque` persisted per joint, and 0.0 (a zero-torque coast) where not configured | M | §5.3, §5.4 |
| ROBO-17 | Emits `JointStateArray` with 64-bit `reference_obs_ns`, `obs_offset_ns`, `temp_c_ddeg`, `bus_voltage_cv`, `fault_flags`, `status_flags`, and a valid presentation-time `avtp_timestamp` when using TSCF | M | §4.1, §4.3.3 |
| ROBO-18 | Exposes an IEEE 1722.1 Entity on priority 0 for ADP discovery, AEM controls, `MEMORY_OBJECT` metadata/firmware, and AECP notifications | M | §6.2 |
| ROBO-24 | Sends `JointStateArray` as an `ACF_GPC` message with `gpc_msg_id = 8C:1F:64:36:C0:08` and a CRC-32C trailer computed as §5.1 specifies, in TSCF whenever the stream is described and connected through ATDECC | M | §4.1, §4.2, §5.1 |
| ROBO-25 | Encodes multi-octet integer fields big-endian and `float32` fields as IEEE 754 binary32, big-endian, and sets the reserved bits of `system_flags`, `fault_flags`, and `status_flags` to 0 | M | §4.3 |
| ROBO-26 | Latches each accepted command into its local control loop at the command's `t_exec` | M | §4.1, §5.4 |
| ROBO-27 | Supports configuring the safety parameters of §5.3 per joint or per group, and uses the §5.3 default for each parameter that is not specified | M | §5.3 |
| ROBO-28 | If it is dynamically attached or hot-swappable, acquires its stream multicast addresses with MAAP, and does not reuse a persisted MAAP address without first re-acquiring or defending it on link-up | M | §6.1 |
| ROBO-29 | If it reports a joint that a separate device drives, sets `JOINT_UNREACHABLE` and reports SafeTorqueOff for that joint when it loses contact with the device, until it reaches the device again and the fault is cleared, and sets the flag in no other case | M | §4.3.3 |

---

## Annex A. Reference Control and Sensor Sampling Targets (informative)

This annex gives non-normative targets for sampling rates, control loop frequencies, and latency budgets, together with priority mappings under §3.1, for two representative platforms: high-agility humanoid, bipedal, and quadrupedal robots; and autonomous mobile robots / automotive ADAS drive-by-wire systems.

### A.1 Humanoid, Bipedal, and Quadrupedal Robotics (Agile Locomotion and Dexterous Reflexes)

Fast reflexes and stable interaction under stiff contact, across running, push recovery, dexterous manipulation, and physical human-robot interaction, depend on separating fast local reflexes from networked whole-body coordination, rather than on streaming raw 20 kHz motor or taxel data over Ethernet:

| Subsystem | Local MCU / Sensor Rate | Networked Stream Rate | End-to-End Reflex Latency Target | Priority (§3.1) | Rationale |
|-----------|-------------------------|-----------------------|----------------------------------|-----------------|-----------|
| Motor current / torque (FOC) | 20 to 50 kHz (20 to 50 µs) | Local only | < 100 µs | Local | Matches the PWM carrier; makes each joint behave as an ideal torque source on sudden impact |
| Local joint impedance (`kp`, `kd`) | 4 to 20 kHz | Setpoints at 2 kHz (4 kHz stretch) | < 250 µs | 6 (setpoints) | Evaluates `torque_ff + kp*e + kd*de` locally from the joint encoder, with near-zero phase lag |
| Whole-body cyclic actuation | Local FOC | 2 kHz (500 µs) target; 4 kHz (250 µs) stretch | < 1 ms sense-to-actuate | 6 | 10 to 20x above the mechanical resonance of limbs and drivetrains (20 to 150 Hz); leaves a 150 to 250 µs compute budget |
| Foot and wrist 6-axis F/T | 2 to 4 kHz (anti-aliased) | 2 kHz (locked 1:1 to control cycle) | < 500 µs | 6 (SR C) | Cleanly captures the steep 2 to 5 ms contact transients of rigid heel strikes and insertions |
| Fingertip slip / micro-vibration | 2 to 4 kHz (piezo, barometric, shear) | 1 kHz continuous plus slip event stream | < 1 to 2 ms (local hand reflex < 500 µs) | 6 (SR C) | Incipient stick-slip and hard-contact vibrations lie in the 50 to 800 Hz band (the human Pacinian band) |
| Dense whole-body tactile skin | 200 to 500 Hz taxel scan | 100 to 250 Hz spatial map plus impact event stream | < 5 to 10 ms | 6 (SR C, impact), 3 (SR A, map) | Static pressure, object weight, and body collision localization lie below ~100 Hz |
| Optical tactile fingertips | 60 to 120 Hz (global shutter) | 60 to 120 Hz | < 15 ms | 3 or 2 (SR A/B) | High-spatial-resolution reconstruction of geometry and shear; pairs with 2 kHz piezo or barometric sensing for fast slip detection |
| Chassis / head IMU | 1 to 4 kHz | 1 kHz | < 1 ms | 6 (SR C) | Synchronized to the Working Clock for state estimation and visual-inertial odometry |
| Whole-body MPC / RL policy | Internal to compute | 50 to 200 Hz | 5 to 20 ms | Internal | Feeds smooth trajectory references and impedance gains into the 2 kHz whole-body controller |

- **2 kHz networked loop with local impedance control:** A 1 kHz (1 ms) loop is already faster than the human monosynaptic spinal reflex (~25 to 40 ms), but rigid contact and stiff force control benefit substantially from 2 kHz (500 µs). Because `JointCommand` (§4.3.2) carries `kp` and `kd` directly to each joint MCU, high-rate PD damping runs locally at 4 to 20 kHz with zero wire delay. Raising the networked loop to 4 kHz (250 µs) is practical in Tier 2 (or on 1 Gb/s limb links with limb-sized frames) for ultra-stiff assembly or haptic teleoperation, whereas network rates above 4 kHz give diminishing returns compared with faster local reflexes.
- **Tactile sensing split by frequency:** Separating local slip and impact detection at 2 to 4 kHz (which emits SR Class C event streams on threshold crossings) from whole-body spatial maps at 100 to 250 Hz prevents thousands of idle taxels from saturating limb links, while keeping reaction times to grasp slip and collisions under 1 to 2 ms.

### A.2 Autonomous Mobile Robots and Automotive ADAS / Drive-by-Wire

Wheeled autonomous vehicles and heavy mobile robots have lower mechanical resonance frequencies than bipedal limbs (chassis, suspension, steering rack, and braking hydraulics typically resonate at 2 to 30 Hz). They also carry more perception bandwidth (multi-camera surround vision, 4D imaging radar, and multi-beam LiDAR) and have strict safety-integrity requirements on their steer-by-wire and brake-by-wire paths:

| Subsystem | Local ECU / Sensor Rate | Networked Stream Rate | End-to-End Reflex Latency Target | Priority (§3.1) | Rationale |
|-----------|-------------------------|-----------------------|----------------------------------|-----------------|-----------|
| Traction / EPS / EMB motor FOC | 10 to 20 kHz (50 to 100 µs) | Local only | < 200 µs | Local | Smoothly drives steering assist, electro-mechanical brakes (EMB), and traction inverters |
| Steer-by-wire / brake-by-wire / torque vectoring | Local 1 to 2 kHz inner servo | 500 Hz to 1 kHz (1 to 2 ms) target; 200 Hz minimum | < 2 to 5 ms | 6 | 10 to 30x above the mechanical bandwidth of vehicle yaw, steering, and brakes (5 to 30 Hz); supports responsive ABS, ESC, and other stability reflexes |
| Emergency brake / AEB / STO trigger | Local safety monitor | Event-driven plus 100 Hz `SafetyHeartbeat` | < 1 to 2 ms wire delivery | 7 (STO/HB), 6 (SR C, AEB event) | Immediate collision-avoidance actuation and fail-operational fallback across redundant paths (802.1CB FRER optional) |
| Wheel-speed, steering-angle, brake-pressure sensors | 1 to 2 kHz | 500 Hz to 1 kHz (locked to control cycle) | < 1 to 2 ms | 6 (SR C) | Feeds ABS/ESC slip estimation, odometry, and dead reckoning on one shared Working Clock |
| 6-axis chassis IMU / GNSS-INS | 1 kHz IMU; 10 to 50 Hz GNSS | 200 Hz to 1 kHz IMU; 10 to 50 Hz GNSS | < 2 ms (IMU) | 6 (SR C) or 3 (SR A) | High-rate attitude and acceleration data for ego-motion compensation of LiDAR and radar sweeps |
| 4D imaging radar | Internal chirp processing | 20 to 50 Hz (20 to 50 ms) | < 20 ms | 3 or 2 (SR A/B) | Point-cloud / range-Doppler frames aligned to the Working Clock for all-weather obstacle tracking |
| 3D LiDAR | 10 to 20 Hz spin / solid-state | 10 to 20 Hz (packetized continuously) | < 20 ms | 3 or 2 (SR A/B) | High-throughput point streams, confined by VLAN and PSFP rules to perception trunks of 1 Gb/s or faster |
| Surround and front ADAS cameras | 30 to 60 Hz (global shutter) | 30 to 60 Hz (CVF, RVF, or 1722-2025 GISF) | < 15 to 33 ms | 3 or 2 (SR A/B) | Coherent multi-camera shutter synchronization through the Working Clock; CBS shaping prevents bursts from delaying control traffic |
| Ultrasonic / short-range proximity | 20 to 50 Hz | 20 to 50 Hz plus close-contact alert event stream | < 5 to 10 ms (alert) | 6 (SR C, alert), 2 (SR B, stream) | Low-speed parking, docking, and bumper-proximity reflexes |
| ADAS sensor fusion and path planning | Internal to compute | 20 to 50 Hz (20 to 50 ms) | 20 to 50 ms | Internal | Computes drivable trajectories and longitudinal and lateral targets for the 500 Hz to 1 kHz drive-by-wire controller |

- **Coexistence and redundancy:** Because ADAS drive-by-wire loops run at 500 Hz to 1 kHz (1 to 2 ms cycles) while multi-camera and LiDAR perception consumes hundreds of megabits per second on gigabit trunks, Tier 1 (1 Gb/s trunks with CBS + PSFP) meets automotive latency bounds. Tier 2 adds TAS (802.1Qbv), recommended Frame Preemption (802.1Qbu / 802.3br), and optional FRER (802.1CB) plus 802.1AS-2025 Hot Standby on safety-critical steer-by-wire and brake-by-wire paths.

---

## Annex B. Gateway to an EtherCAT Segment (informative)

Many drives and sensors available for robots use EtherCAT (IEC 61158 Type 12, and CPF 12 in IEC 61784-2-12). This annex describes how a gateway attaches a segment of such devices to a network of this profile. It adds no requirements: the gateway is a zonal endpoint (§1.1), and the requirements of this profile for an actuator or zonal endpoint apply to it for each joint behind it.

EtherCAT is a registered trademark and patented technology, licensed by Beckhoff Automation GmbH, Germany.

### B.1 Gateway Model

The gateway has a port on the network of this profile and a port that is the master of an EtherCAT segment. It ends the streams of this profile and exchanges process data with the devices of the segment.

- EtherCAT frames stay on the segment. The gateway does not forward them, and this profile does not define a way to carry them across the network. The EtherCAT Technology Group defines one for TSN networks in general (ETG.1700), which this annex does not use.
- The streams of this profile stay on the network. The devices of the segment do not see them, and they do not run IEEE 802.1AS or IEEE 1722.1.
- To a controller, the gateway is an endpoint with one slot for each joint (§6.1). The controller does not need to know that EtherCAT is behind it.
- The gateway declares the conformance tier (§1.2) that its network port meets.

### B.2 Time and Cycle Alignment

The devices of a segment share a time base through EtherCAT's distributed clocks. The reference clock of a segment is its first device that has a distributed clock, and the master keeps the other devices aligned to it. The gateway relates that time base to the Working Clock (§2.1). It either steers the reference clock to the Working Clock, or measures the offset and rate between the two and converts each time that crosses it. While the Working Clock is in use it does not step, so a segment that is steered to it does not step either.

The gateway runs the segment at the cycle period `T_cycle` of the command stream, or at a period that divides it evenly. It places the synchronization event of each drive, the instant at which the drive takes its new setpoint, at the execution time `t_exec` of the command (§4.1).

A command needs time to pass through the gateway and the segment. With `T_ecat` for the cycle period of the segment and `T_gw` for the longest time the gateway takes to process a command, a command reaches a drive in time when it arrives at the gateway no later than:

```text
t_exec - T_ecat - T_gw
```

The controller allows for this when it chooses `t_exec`, and the sum stays within `max_exec_horizon_ns` (§5.3). The gateway rejects a command that arrives later with `DEADLINE_MISS`, as an actuator does (§5.2).

For joint state, the gateway converts the time at which the drives latched their inputs to Working Clock time and sends it as `reference_obs_ns`, with any difference between drives in `obs_offset_ns` (§4.3.3). The state that a controller receives through a gateway is up to `T_ecat` older than the state of an actuator connected directly, and its timestamps say so.

### B.3 Mapping to the Drive Profile

Most EtherCAT drives follow the CiA 402 drive profile (IEC 61800-7-201 and IEC 61800-7-301). The gateway maps each `JointCommand` slot (§4.3.2) to the objects of one drive:

| `command_mode` | Drive mode (object `0x6060`) | Objects written |
|----------------|------------------------------|-----------------|
| `4` Position | Cyclic synchronous position (8) | Target position `0x607A`, with `velocity_rad_s` as velocity offset `0x60B1` and `torque_ff_nm` as torque offset `0x60B2` |
| `5` Velocity | Cyclic synchronous velocity (9) | Target velocity `0x60FF`, with `torque_ff_nm` as torque offset `0x60B2` |
| `3` Torque | Cyclic synchronous torque (10) | Target torque `0x6071` |
| `2` Impedance | Cyclic synchronous torque (10) | Target torque `0x6071`, computed by the gateway |
| `1` Damping, `0` Disabled | None | Controlword `0x6040` only |

The drive profile has no impedance mode. For `command_mode` 2 the gateway computes the torque itself from `position_rad`, `velocity_rad_s`, `torque_ff_nm`, `kp` and `kd` and the latest measured position and velocity. Its loop runs once per segment cycle, so it is slower than the loop of an actuator that implements the mode itself, and the stiffness it can hold is lower.

`max_torque_q12_4` maps to the maximum torque `0x6072`. Each `JointState` slot (§4.3.3) is filled from the position actual value `0x6064`, the velocity actual value `0x606C`, the torque actual value `0x6077` and the DC link voltage `0x6079`.

The drive profile counts position in encoder increments and torque in thousandths of the rated torque of the motor. The gateway converts these to the radians and newton metres of this profile, at the joint and not at the motor, so it holds the gear ratio, the encoder resolution and the rated torque of each joint.

### B.4 Safety States and Faults

The gateway runs the actuator safety state machine (§5.4) for each joint and drives the state machine of the drive profile through the controlword `0x6040` to match:

| State of this profile | State of the drive |
|-----------------------|--------------------|
| Init, Armed | Switched on or below, with no torque |
| Active, CommandCoast | Operation enabled |
| Damping | Operation enabled in cyclic synchronous torque mode, with the gateway computing the damping torque |
| SafeTorqueOff | Switch on disabled, with the brake engaged |

- **Drive faults.** The gateway reads the statusword `0x6041` and the error code `0x603F` of each drive and sets `OVERTEMP`, `OVERCURRENT` or `BUS_VOLTAGE` in the joint's `fault_flags`. A drive in its fault state is reported as SafeTorqueOff.
- **Loss of a drive.** When a drive stops answering or the segment is broken, the gateway sets `JOINT_UNREACHABLE` (§4.3.3) for each joint it can no longer reach, reports the joint as SafeTorqueOff, and sends an unsolicited notification (§6.2).
- **Loss of the gateway.** A drive stops by its own process data watchdog when the frames of the segment stop. The watchdog period is set no longer than the time this profile allows an actuator before it enters Damping.
- **Integrity.** The gateway verifies the CRC-32C of this profile (§5.1), and that protection ends there. On the segment, the frame check sequence and the working counter of EtherCAT detect errors. A safety case covers the gateway and the segment as part of the path.
- **Functional safety.** Safety over EtherCAT (IEC 61784-3-12) is outside this annex. The hardware Safe Torque Off line of each drive is wired as for any other actuator and does not depend on the gateway.

### B.5 Entity Model and Other Devices

The gateway has one IEEE 1722.1 entity (§6.2). Its command STREAM_INPUT and its state STREAM_OUTPUT carry one slot for each drive, in the order of the segment unless configured otherwise. It can offer the parameters of a drive that this profile exposes as CONTROL descriptors, such as gain limits and homing, by reading and writing the object dictionary of the drive.

A device of the segment that is not a drive, such as a force and torque sensor or an input and output module, can be carried in the sensor and event streams of the Robotics TSCF Streams Profile.

### B.6 Limits

- The gateway is a single point of failure for every joint of its segment.
- A segment adds at least `T_ecat + T_gw` to the command path and up to `T_ecat` to the state path. The round-trip budget of §3.2 includes both.
- The joints behind a gateway share its conformance tier and its network link, so a fault on that link stops all of them.

---

## Annex C. Comparison with EtherCAT (informative)

This annex helps a designer choose between this profile and EtherCAT for each part of a robot. It adds no requirements. The two solve different problems: EtherCAT is a fieldbus for one controller and its devices, and this profile lets control, perception and media share one switched network. The trademark notice of Annex B applies here too.

The statements about EtherCAT come from public material of the EtherCAT Technology Group (ETG) and its suppliers, listed in C.4. Figures marked as published are those organizations' own and have not been measured for this profile. The figures for this profile are calculated in §3.2 and have not been measured either.

### C.1 Side by Side

| Subject | EtherCAT | This profile |
|---------|----------|--------------|
| Topology | Line, tree or star without switches, with up to 65,535 devices on a segment [1]. Only the main device originates frames, and each device reads and writes its data as the frame passes [1] | A switched network of bridges and endpoints (§1.1). Any endpoint can send streams, and several controllers can share the network |
| Cycle time | Designed for cycles of 100 µs or less [1]. Published figure: communication with 100 servo axes takes 100 µs [2] | 1 to 4 kHz loops (§1). Each bridge stores and forwards the frame: a 7-slot command takes 20.32 µs per hop at 100 Mb/s, plus up to 46.40 µs of blocking in Tier 1 (§3.2) |
| Synchronization | Distributed clocks, with a published jitter well below 1 µs [1] | IEEE 802.1AS Working Clock, shared by drives, sensors and cameras (§2.1). This profile states no figure for its accuracy |
| Mixed traffic | Other Ethernet traffic is tunneled through the segment without disturbing the process data [1]. The base rate is 100 Mb/s, and EtherCAT G raises it to 1 Gb/s or 10 Gb/s [3] | Control, AVB media, perception and best-effort traffic share the links, with reserved bandwidth and bounded interference (§3) |
| Safety integrity | Safety over EtherCAT (IEC 61784-3-12) is a safety protocol developed to IEC 61508 SIL 3 and approved by a notified body [4] | CRC-32C, counters and a safety state machine on a black channel (§5). They carry no SIL or PL claim by themselves (§5.4) |
| Cable redundancy | A second port on the main device closes the line into a ring, with a published recovery time below 15 µs [1] | Optional frame replication (IEEE 802.1CB) on Tier 2 torso rings (§1.2) |
| Hardware | The main device uses a standard Ethernet port. Every other device needs an EtherCAT controller, as a chip, in an FPGA or in a microcontroller [1] | Endpoints need IEEE 802.1AS and the framing of §4. Bridges need shaping and ingress policing (§1.2) |
| Availability | An established market: Beckhoff reports 3,000 registered vendors [3], and manufacturers have to run a conformance test before they sell a device [1] | A draft. No version has been ratified, so there is no base of certified devices to choose from |

### C.2 Where Each Fits

EtherCAT is the better fit when:

- the drives and sensors have to be bought now, from several suppliers;
- the task is one controller closing fast loops over many axes, particularly above 4 kHz or on long daisy chains at 100 Mb/s, where a store-and-forward delay at each hop costs the most;
- the safety case needs a safety protocol that has already been assessed.

This profile is the better fit when:

- cameras, LiDAR, microphones and control loops share trunks, and media must not delay control;
- actuation and perception need one time base across the whole robot;
- several computers send or receive the same streams, or tools are discovered and connected as separate network endpoints (§6);
- each joint runs its own impedance loop from the gains in the command (§4.3.2).

Neither list decides the matter alone. EtherCAT also supports connecting parts of a segment while it runs (Hot Connect) [1] and, at the rates of EtherCAT G, can carry images [6], and this profile can also run a single limb.

### C.3 Using Both

A robot can keep EtherCAT for its limbs and use this profile for its trunks, joined by the gateway of Annex B. This gives access to existing drives, at the cost of the added delay and the single point of failure described in B.6. Annex B does not cover carrying Safety over EtherCAT through that gateway.

The ETG also defines a way to connect EtherCAT segments to their main device over a TSN network, with the devices of the segments unchanged (ETG.1700) [5]. It addresses a different need: it extends one EtherCAT system across a TSN network, while the gateway presents the drives as endpoints of this profile.

### C.4 Sources

Read in December 2026:

1. ETG, [EtherCAT, the Ethernet Fieldbus](https://ethercat.org/en/technology.html)
2. Beckhoff, [AX5000 user manual, System properties](https://infosys.beckhoff.com/content/1033/ax5000_usermanual/13129626251.html)
3. Beckhoff, [EtherCAT](https://www.beckhoff.com/en-en/products/i-o/ethercat/)
4. ETG, [Safety over EtherCAT Overview](https://ethercat.org/download/documents/Safety_over_EtherCAT_Overview.pdf)
5. ETG, [EtherCAT and TSN Introduction](https://www.ethercat.org/download/EtherCAT_and_TSN_Introduction_EN.pdf)
6. Beckhoff, [EtherCAT G](https://www.beckhoff.com/ethercatg/)
