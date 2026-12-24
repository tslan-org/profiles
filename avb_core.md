# AVB Core Profile

A profile for talkers, listeners and bridges on a wired AVB network. It lists the smallest set of clarifications to IEEE 802.1AS and IEEE 802.1Q stream reservation that devices need in order to synchronize, reserve and connect reliably, regardless of the domain (for example audio, video, voice assist or robotics).

Version: 1.0-draft

---

## 1. Scope

IEEE 802.1BA defines AVB by reference to IEEE 802.1AS (gPTP), IEEE 802.1Q (stream reservation and shaping) and IEEE 1722 (AVTP). Devices that implement those standards correctly can still fail to work together, because the standards leave some values and behaviors open, and because some of their requirements are often missed. Other specifications have closed some of these gaps, each targeting a specific domain such as professional audio. Many of the choices made in this profile are intended to preserve compatibility with those specifications.

Each requirement is written out in full in this profile. The table of §8 shows how each requirement interacts with the IEEE standards.

- **Time synchronization:** rules for every port that keep `asCapable` stable, intervals and timeouts for the media clock domain, and a Working Clock domain for control systems, with a query that reports its state (§2).
- **Stream reservation:** MRP timers and PDU handling, SR class domains, VLAN membership, and reservation parameters (§3).
- **Connections:** a listener that is bound to a stream connects to it whenever the stream is advertised, with no controller present (§4).
- **Entity model:** the ATDECC entity that every talker and listener has, with the descriptors, locking, notifications and commands that all of them share, and a query that lists the profiles a device follows (§5).
- **Core requirements that are often missed:** a checklist, with no new rules (§6).
- **Comparison:** how each requirement relates to the IEEE standards (§8).

Stream formats, media clock distribution and redundancy are out of scope. The profile for each kind of stream specifies its stream formats and the descriptors of its streams.

### 1.1 Roles

- **Talker:** an end station that sends one or more AVTP streams.
- **Listener:** an end station that receives one or more AVTP streams.
- **Bridge:** an IEEE 802.1Q bridge that relays gPTP time and takes part in MSRP and MVRP. An end station with a built-in bridge meets the requirements of both roles.

Unless a requirement names a role, it applies to all three.

### 1.2 Relation to Other Profiles

§4 lets a talker advertise a stream at all times, and lets a listener connect from the advertisement alone. Some talkers advertise a stream only after a listener has probed it, and some listeners learn a stream's parameters from the answer to their probe. This profile therefore requires a talker to answer a probe, and recommends that a listener send one, so that its devices and such devices can connect to each other (§4.4).

The AVB Lite Profile specifies what an endpoint does when it is connected to a non-AVB bridge, and the AVB Wireless Profile specifies what a wireless endpoint and a wireless bridge do. Where they differ from this profile, they state the difference.

The tsLAN Robotics Profile uses the Working Clock domain of §2.4, and adds what a robot does when that clock is in holdover or lost. The Working Clock domain (domain 1) is not required of a device that uses only a media clock. The Working Clock domain is intended for time-sensitive applications with requirements that differ from media streaming such as robotics sensor fusion and actuator control.

### 1.3 Draft Notes (informative)

The following points are open in this draft:

- **Bridges.** Whether this profile covers bridges at all, and which of the MRP requirements of §3.1 apply to them, is not settled.
- **Leave timing.** The 5 s LeaveTime and the immediate Leave of §3.1 depart from IEEE 802.1Q, and are recommendations. They need testing against a wider range of bridges before they could become requirements.

---

## 2. Time Synchronization

A device implements IEEE 802.1AS as IEEE 802.1BA requires. IEEE 802.1AS-2020 measures link delay once for each port and shares the result among the gPTP domains that use the port, whereas each domain has its own grandmaster, intervals and timeouts. This section follows that division: §2.2 applies to every port, whatever domains it carries, and §2.3 and §2.4 each apply to one domain.

### 2.1 Domains

| | Domain 0 (media clock) | Domain 1 (Working Clock) |
|---|---|---|
| Required | Supported by every device (IEEE 802.1AS-2020 §7.2.3). The profile that a device follows states whether the domain runs | Only of a device whose profile uses a Working Clock |
| Use | Presentation times of media streams | Control cycles, execution and observation timestamps, and gate schedules |
| Timescale | PTP | Arbitrary and monotonic (`ARB`) |
| Grandmaster selection | BTCA | Fixed port roles |
| Sync interval | 125 ms | 7.8125 ms or 15.625 ms |
| Loss of the grandmaster | Continue on the local clock while another grandmaster is elected (§2.3) | Hold over for a short, bounded time, then report the clock as lost (§2.4) |
| Steps and rate changes | Not limited | No steps; rate changes limited (§2.4) |

The two domains are independent. A step, a rate change or a change of grandmaster in domain 0 shall not disturb domain 1.

The division into a Working Clock and a universal time domain follows IEC/IEEE 60802 (informative).

### 2.2 Ports

**Pdelay interval.** A port that sends `Pdelay_Req` at the default interval of 1 s shall keep each interval between 900 ms and 1500 ms.

**Fast start.** A port may start with a shorter Pdelay interval so that it becomes `asCapable` sooner, and a port that carries domain 1 shall support an `initialLogPdelayReqInterval` of `-5` (31.25 ms). At that interval, the `MDPdelayReq` state machine (IEEE 802.1AS-2020 §11.2.19) completes two Pdelay exchanges in about 31 ms, which establishes `meanLinkDelay`, `neighborRateRatioValid` and `asCapableAcrossDomains` within IEEE 802.1AS-2020. Once its measurements have converged, the port may do either of the following:

- lengthen its Pdelay interval through signaling, to at most 1 s (`logPdelayReqInterval` of `0`). The limit keeps the port's `neighborRateRatio` current enough for the devices beyond it to follow a change in the grandmaster's oscillator;
- on a link of fixed length, stop recomputing the link delay by setting `useMgtSettableComputeMeanLinkDelay` to TRUE and `mgtSettableComputeMeanLinkDelay` to FALSE (IEEE 802.1AS-2020 §11.2.21).

Because `meanLinkDelay` is read-only (IEEE 802.1AS-2020 §14.8.8), loading a calibrated delay in advance, without measuring it, requires a mechanism outside IEEE 802.1AS (informative).

Sharing one link delay measurement among domains is the Common Mean Link Delay Service of IEEE 802.1AS-2020. A neighbor that measures link delay for domain 0 alone cannot carry domain 1 (informative).

**asCapable.** A port drops every stream when its `asCapable` becomes FALSE, because the port is then a boundary of the SRP domain (IEEE 802.1BA). The following rules keep `asCapable` from changing without cause:

- **Start-up.** A port shall set `asCapable` to TRUE after at least 2 and at most 5 successful Pdelay exchanges, where an exchange is a `Pdelay_Resp` and a `Pdelay_Resp_Follow_Up` received in answer to the port's `Pdelay_Req`. This bounds the time a port takes to become `asCapable`. A port that carries domain 1 shall do so after 2 exchanges, because 5 exchanges at the fast start interval take about 156 ms.
- **Turnaround time.** A port shall send its `Pdelay_Resp` within 15 ms of receiving the `Pdelay_Req`. A port that receives responses later than 10 ms, but before it sends its next `Pdelay_Req`, should not set `asCapable` to FALSE for that reason.
- **Negative link delay.** Timestamp noise on a short link can make the measured link delay slightly negative. A measured link delay between −80 ns and 0 ns shall not cause `asCapable` to become FALSE.
- **Several responders.** A switch that does not implement gPTP forwards `Pdelay_Req` to every port, and each device behind it answers. A port that receives responses from more than one clock identity to each of three successive `Pdelay_Req` messages shall stop sending `Pdelay_Req`. A port whose Pdelay interval is shorter than 1 s shall do so only when this has continued for every `Pdelay_Req` over at least 3 s, which is the time that three requests take at the default interval, so that a device that floods link-local frames briefly while it starts does not stop Pdelay on a fast-start port. It shall resume when the link goes down and comes up, when the port is disabled and enabled, or after 5 minutes. IEEE 802.1AS-2020 already sets `asCapable` to FALSE on such a port, so the rule stops no stream; it stops the requests that draw the responses. An endpoint that implements the AVB Lite Profile falls back to AVB Lite on the first such `Pdelay_Req` instead (AVB Lite Profile, §2.2).

### 2.3 Domain 0: Media Clock

The intervals and timeouts of this section apply to every device, whatever streams it sends or receives. The rules for grandmaster changes depend on what the device does with domain 0 time:

| | Applies to |
|---|---|
| Talker sets the `tu` bit | Every stream whose timestamps are in domain 0 time |
| Listener lets its media clock run free | A listener that recovers a media clock from a stream |
| Media clock holdover of 5 s | A device that has a media clock |
| Bridge propagates the change within 50 ms | Every bridge |

A listener of a stream that has no media clock, such as a sensor stream, should treat the stream's timestamps as uncertain while `tu` is set: for example, it marks the data, or does not combine it with data from other sources. A stream whose timestamps are in Working Clock time is not affected by a change of grandmaster in domain 0, and §2.4 applies to it instead.

**Intervals.** A port that sends at the default intervals shall keep every interval within the following limits:

| Message | Default interval | Minimum | Maximum |
|---------|------------------|---------|---------|
| Announce | 1 s | 900 ms | 1500 ms |
| Sync | 125 ms | 112.5 ms | 187.5 ms |

The limits allow a sender to be up to 10% early and up to 50% late, so that a device with limited processing power can favor the slower side. The limits apply to the messages that a device originates. A device that relays time, whether a bridge or an end station with a bridge inside it, sends each Sync when it receives one from upstream, so the intervals of relayed Sync messages follow the upstream sender's. A bridge to another medium, such as an access point of the AVB Wireless Profile, may instead discipline its own clock and originate the messages it sends, and the limits then apply to it. Such a device may also send Sync at intervals as short as half the nominal interval, so a receiver can observe Sync intervals as short as 56.25 ms (informative).

**Timeouts.** A port shall not time out earlier than the default, and shall time out no later than the maximum:

| Timeout | Default | Maximum |
|---------|---------|---------|
| Announce receipt | 3 s | 4.5 s |
| Sync receipt | 375 ms | 562.5 ms |
| Follow_Up receipt | 125 ms | 187.5 ms |

**Grandmaster changes.** When the grandmaster changes, time may jump, and each device learns of the change at a different moment.

- A talker shall set the `tu` (timestamp uncertain) bit as IEEE 1722-2016 §4.4.4.7 specifies. It should keep the bit set for 0.25 s after a change of grandmaster.
- A listener should let its media clock run free while `tu` is set, and for a time after `tu` is cleared, because the talker may have locked to the new grandmaster before the listener has heard of it.
- A device should be able to hold its media clock for at least 5 s without losing samples.
- A bridge should propagate a change of grandmaster within 50 ms. To do so, it sends an Announce message on its timetransmitter ports as soon as its grandmaster changes, without waiting for the next Announce interval.

### 2.4 Domain 1: Working Clock

A Working Clock is the time base of a control system: its devices act and measure at instants of Working Clock time. It therefore has to lock quickly, never jump, and be reported as lost promptly when it fails. This section applies to a device whose profile uses a Working Clock, and that profile states which devices these are.

**Port roles.** In IEEE 802.1AS-2020 §10.3.1, `externalPortConfigurationEnabled` is set for each PTP Instance, that is, for each domain, and not for each link.

- Every PTP Instance in domain 1 shall set `externalPortConfigurationEnabled` to TRUE, and shall configure the `desiredState` of each of its ports that carries domain 1 as `TimeTransmitterPort`, for a port that faces away from the grandmaster, or `TimeReceiverPort`, for a port that faces it. A port that does not carry domain 1 is a `DisabledPort` in that domain.
- Announce messages are still sent in domain 1 (IEEE 802.1AS-2020 §10.3.14, `PortAnnounceInformationExt`), at a slow interval, by default 1 s (`initialLogAnnounceInterval` of `0`), to carry the grandmaster's clock properties. Because the port roles are fixed, a slow Announce interval does not delay lock. A variant that sends no Announce messages departs from IEEE 802.1AS and must be configured identically on every device in domain 1.
- BTCA runs only in domain 0.

**Sync interval and lock.** Every device in domain 1 shall support `initialLogSyncInterval` values of `-7` (7.8125 ms) and `-6` (15.625 ms). With the fast start of §2.2, and Sync every 7.8125 ms, a device locks within 50 ms of link-up to a neighbor that is already synchronized.

**Grandmaster.** While the Working Clock is in use, its grandmaster:

- shall never step;
- shall change its rate by no more than 1 ppm over any 1 s interval;
- shall keep its rate within ±100 ppm of nominal.

The profile that uses the Working Clock states when it is in use. A grandmaster that runs free on its oscillator typically meets these limits. A Working Clock that follows an NTP-disciplined system clock, as a hardware clock steered from the system clock does, does not (informative). The limits keep the time error that the grandmaster's rate changes cause at an endpoint below about 100 ns, provided that the endpoint's servo has a natural frequency of 1 Hz or more; at 0.5 Hz, a ramp at the limit alone causes about 100 ns (informative). The ±100 ppm limit keeps the rate ratio that any endpoint measures within the ±200 ppm that endpoints accept, because IEEE 802.1AS-2020 B.1.1 allows the endpoint's own oscillator ±100 ppm (informative).

**Integrity and holdover.**

- An endpoint shall check each Sync of domain 1 for plausibility against its local oscillator before it uses it. By default, it rejects a Sync that departs by more than 5 µs from the time it expects, and a rate ratio outside ±200 ppm.
- An endpoint shall enter holdover when no valid Sync has arrived for `syncReceiptTimeout` Sync intervals, 3 by default as in IEEE 802.1AS-2020. A Sync that the plausibility check rejects counts as missing. In holdover, the endpoint continues on its local oscillator.
- The holdover time, 50 ms by default, shall be counted from the last valid Sync, not from the start of holdover, so that the endpoint runs on its local oscillator for no longer than that time whatever the Sync interval. This limits the drift of a 50 ppm crystal to 2.5 µs. With the default values, an endpoint enters holdover 23.4 ms after the last valid Sync at an interval of 7.8125 ms, or 46.9 ms at 15.625 ms, and the holdover time ends at 50 ms.
- An endpoint shall indicate that it is in holdover, and, if synchronization has not returned when the holdover time ends, that the clock is lost. The profile that uses the Working Clock specifies how the endpoint indicates these states and what it does in them, and a controller can read them with the status query of §2.5.
- A talker of a stream whose timestamps are in Working Clock time should set the `tu` bit while it is in holdover, and after any discontinuity of the Working Clock.
- An endpoint whose PTP hardware clock runs free can expose Working Clock time as a linear mapping from its local clock, with a rate ratio and a discontinuity count, which avoids stepping or slewing the hardware clock (informative).

**Redundancy (informative).** A system with two grandmaster-capable devices or a redundant ring can run IEEE 802.1AS-2025 Hot Standby, with domain 2 tracking domain 1 over fixed reverse paths, for failover without a time step, and can apply IEEE 802.1ASed fault-tolerant time selection across the redundant domains. Segments on 10BASE-T1S multidrop Ethernet can synchronize over half-duplex links with the draft amendment IEEE P802.1ASds once it is final.

### 2.5 Working Clock Status Query

A controller reads the state of a device's Working Clock through the Working Clock status query, so that a system's supervisor, or a test tool, can see whether a device is locked, in holdover or has lost the clock (§2.4) without access to the device itself. A device that implements domain 1 and has an ATDECC entity should answer the query.

The query is an IEEE 1722.1 AECP `VENDOR_UNIQUE_COMMAND` / `VENDOR_UNIQUE_RESPONSE` exchange (IEEE 1722.1-2021 §9.6) under the MA-S of the AVB Lite Profile, with the sub-protocol identifier `0x00A`:

| Bits  | Field | Value |
|-------|-------|-------|
| 47 to 12 | MA-S OUI | `0x8C1F6436C` |
| 11 to 0  | Sub-protocol identifier | `0x00A` |

On the wire, this identifier is encoded as the 6 bytes `8C 1F 64 36 C0 0A`.

The command and the response both begin with the following fields after `protocol_id`:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 0 | 2 | `u` (bit 15), `command_type` (bits 14 to 0) | `u` is 0; `command_type` is `0x0000`, GET_WORKING_CLOCK_STATUS |
| 2 | 2 | `descriptor_type` | AVB_INTERFACE (`0x0009`) |
| 4 | 2 | `descriptor_index` | The AVB_INTERFACE descriptor to which the status applies |

The command carries no further fields. The response continues with the following fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 6 | 1 | `flags` | Bit 0 RUNNING: domain 1 runs on the interface. Bit 1 GRANDMASTER: the device is the Working Clock grandmaster. Bit 2 AS_CAPABLE: `asCapable` is TRUE on the interface. Bit 3 LOCKED: the device follows the grandmaster, and its last Sync was valid. Bit 4 HOLDOVER: the device is in holdover. Bit 5 LOST: the holdover time has ended without a valid Sync. Bit 6 TIME_VALID: `working_clock_time` is valid. Bit 7 is zero |
| 7 | 1 | `log_sync_interval` | Signed: the `logMessageInterval` of the domain 1 Sync messages that the interface receives, or sends as grandmaster |
| 8 | 2 | `sync_sequence_id` | The `sequenceId` of the last Sync that the device accepted as valid |
| 10 | 8 | `grandmaster_identity` | The clock identity of the Working Clock grandmaster |
| 18 | 4 | `syncs_valid` | The number of Syncs accepted as valid |
| 22 | 4 | `syncs_rejected` | The number of Syncs that the plausibility check rejected |
| 26 | 4 | `holdover_count` | The number of times the device has entered holdover |
| 30 | 4 | `lost_count` | The number of times the device has lost the clock |
| 34 | 10 | `working_clock_time` | Working Clock time when the command arrived, as a PTP timestamp: 6 octets of seconds and 4 of nanoseconds. Valid when TIME_VALID is set |
| 44 | 1 | `protocol_version` | The version of this query that the device implements: 1 |
| 45 | 1 | reserved | 0 |

- LOCKED, HOLDOVER and LOST are the states of §2.4, and at most one of them shall be set. A grandmaster shall set none of them.
- The counters count from the device's start, and wrap.
- A response's `status` shall take the values of IEEE 1722.1-2021 Table 7-141, under the same names. The values used are: SUCCESS; NOT_IMPLEMENTED when the device has no Working Clock status to give; and NO_SUCH_DESCRIPTOR for an interface that the entity does not have.
- The `protocol_version` field counts changes to this query, and is separate from the version of this profile. A later version only adds fields at the end of the response, and a controller ignores fields that it does not know.

---

## 3. Stream Reservation

A device implements MRP, MSRP and MVRP as IEEE 802.1BA and IEEE 802.1Q require. This section applies to a device that takes part in stream reservation. A device whose streams are all statically provisioned (§4) need not run MRP, and this section then does not apply to it.

### 3.1 MRP

**Timers.** MRP timers shall lie within the following limits. A wireless port follows the AVB Wireless Profile instead where that profile gives other values (AVB Wireless Profile, §4):

| Timer | Default | Minimum | Maximum |
|-------|---------|---------|---------|
| `periodictimer` | 1000 ms | 900 ms | 1500 ms |
| JoinTime | 200 ms | 180 ms | 240 ms |
| `leavealltimer` | 10 s to 15 s | 9.5 s | 15.5 s |

**LeaveTime and immediate Leave.** Two changes to the way a registration ends go together:

- a LeaveTime of 5 s, within 4.5 s to 7.5 s, where IEEE 802.1Q-2022 Table 10-7 gives 600 ms to 1000 ms. The longer time keeps a registration through a brief loss of MRPDUs, which would otherwise drop the stream;
- an immediate Leave: one transition of the MRP Registrar state machine (IEEE 802.1Q-2022 Table 10-4) is changed, so that on receiving a Leave while in the IN state, the Registrar passes directly to MT and indicates the Leave, instead of starting the leave timer and passing to LV. A device then learns at once that a stream has been withdrawn, although its LeaveTime is 5 s.

A device should implement both. A device that does not shall keep the LeaveTime of IEEE 802.1Q-2022 Table 10-7, and shall not use the 5 s LeaveTime without the immediate Leave: with the long LeaveTime alone, each withdrawal waits 5 s at every hop before it is passed on, and the talker keeps sending for that time.

A device that implements the immediate Leave shall apply it to MSRP Talker and Listener attributes only, and not to MSRP Domain attributes or to MVRP. A device that stops a stream may send a Leave for its Domain attributes and declare them again shortly afterwards; with an immediate Leave, the port would be a boundary of the SRP domain in between, and every stream of the class through it would fail.

The immediate Leave is a recommendation and not a requirement because some bridges send a Leave for an attribute and declare it again shortly afterwards, as on a change of TSpec. A device with the immediate Leave then loses the registration briefly and the stream has to be admitted again, where the leave timer of IEEE 802.1Q would have covered the gap. A talker has lost its stream for 3 s in this way, after a bridge's Leave and a new declaration 190 ms apart (informative).

**MRPDU size.** A device that has more declarations for a port than fit in one MRPDU shall send them in several MRPDUs, each within the frame size of the link.

Because MSRP passes Talker declarations to every port, a bridge port can carry about 50 of them in one frame, and a network with more streams than that is not unusual (informative).

**EndMark.** IEEE 802.1Q-2022 §10.8.1.2 lets an MRPDU end with an EndMark of `0x0000` or with the end of the PDU. Where the frame would be padded after the MRPDU, a device shall send the EndMark as `0x0000`, so that a receiver can tell the end of the MRPDU from the padding.

**Malformed MRPDUs.** IEEE 802.1Q-2022 §10.8.3.3 requires a device to discard a badly formed MRPDU. A device may instead process the part of the MRPDU that precedes the invalid field. In either case, it shall discard the rest of the vector attribute list that contains the invalid field, and every message that follows it in the MRPDU.

### 3.2 SR Class Domains

Two ports exchange streams of an SR class only if they declare the same priority for that class. A port that registers a Domain declaration with a different priority, or none, is a boundary of the SRP domain for the class and refuses the class's streams (IEEE 802.1Q-2022 §35.2.1.4 h)). The declaration also carries the class's VLAN, which a talker uses for its streams.

- After start-up and after each link-up, an end station shall declare an MSRP Domain attribute for each SR class that it supports, with the following default values:

| SR class | SRclassID | Default priority | Default VLAN | Class measurement interval | Source of the defaults |
|----------|-----------|------------------|--------------|----------------------------|------------------------|
| A | 6 | 3 | 2 | 125 µs | IEEE 802.1Q-2022 |
| B | 5 | 2 | 2 | 250 µs | IEEE 802.1Q-2022 |
| C | 4 | 6 | 2 | 500 µs | Robotics TSCF Streams Profile, §5.1 |

- If an end station receives a Domain declaration for a class with other values, it shall adopt those values and declare them.
- A device shall send its Domain declarations whatever the state of gPTP on the port.

These rules apply to every SR class, because the tsLAN profiles between them use Classes A, B and C.

The profile that specifies a device's streams states which classes the device supports. One device may support Classes A and B, and another Class C alone. A bridge supports every class that crosses it. IEEE 802.1Q-2022 defines Classes C to G but gives them no default priority or interval, so a network that uses Class C sets the same priority and interval on every device, and the Domain declaration carries the priority and VLAN but not the interval (Robotics TSCF Streams Profile, §5.1).

### 3.3 VLAN Membership

A bridge that filters by VLAN forwards a stream only to ports that are members of the stream's VLAN.

- A talker shall join the VLAN of a stream through MVRP before it sends any frame of that stream.
- A listener shall declare, through MVRP, each VLAN that a stream it is bound to uses.

### 3.4 Reservation Parameters

This section applies to every stream that is reserved with MSRP, whatever it carries and in any SR class. A bridge should reserve for a stream at least the bandwidth that the calculation below gives with step 2 included, so that its reservation is never less than what the talker's shaper lets through, and so that a frame shorter than the minimum Ethernet frame is counted at the size it has on the wire. For an SR class other than A and B, the class measurement interval is the one that the class defines (Robotics TSCF Streams Profile, §5). For a statically provisioned stream (§4), the same values are configured in the bridges instead of being declared.

A talker shall declare each stream with a TSpec whose `MaxFrameSize` is the size of the stream's largest AVTPDU, header included, and whose `MaxIntervalFrames` is the largest number of frames that the stream sends in one class measurement interval of its SR class: 125 µs for Class A and 250 µs for Class B.

A talker shall shape each stream that is reserved with MSRP, and each SR class as a whole, with the credit-based shaper (IEEE 802.1Q-2022 §34.6.1). The profile that specifies a statically provisioned stream states how its talker shapes it, which may be by a schedule instead. A talker shall compute a stream's bandwidth as follows:

1. Add 22 octets to `MaxFrameSize` for the Ethernet header, VLAN tag and FCS. If the result is less than 68, use 68.
2. For a stream that is paced by a media clock, add 1 octet, to allow for a media clock that runs slightly faster than nominal. A stream that is paced by gPTP time itself omits this step.
3. Add 20 octets for the preamble and the inter-packet gap.
4. Multiply by `MaxIntervalFrames`, by the number of class measurement intervals in a second (8000 for Class A, 4000 for Class B, 2000 for Class C at its default interval), and by 8.

The table below is an example for audio. For an AAF stream of *N* channels at 48 kHz, with samples in 32-bit integers and one frame in each class measurement interval, the calculation gives the following values. The profile that specifies a stream format gives the values for that format (informative):

| SR class | Samples per frame | `MaxFrameSize` (octets) | `MaxIntervalFrames` | Bandwidth (kb/s) |
|----------|-------------------|-------------------------|---------------------|------------------|
| A | 6 | 24 × *N* + 24 | 1 | 1536 × *N* + 4288 |
| B | 12 | 48 × *N* + 24 | 1 | 1536 × *N* + 2144 |

---

## 4. Connections

This section applies to every AVTP stream, whatever it carries: audio, video, sensor data or control data, in any SR class. Nothing in it depends on the stream's format. What applies to a stream depends on how the stream is set up:

| | Stream reserved with MSRP | Statically provisioned stream |
|---|---|---|
| Binding and a stable stream ID (§4.1) | Applies | Applies; the binding is part of the device's configuration |
| Talker advertises, and starts on Listener Ready (§4.2) | Applies | Does not apply; the talker sends from start-up, or from when its clock is locked |
| Listener declares Listener Ready (§4.3) | Applies | Does not apply; the listener receives without declaring |
| Listener discards AVTPDUs of another format (§4.3) | Applies | Applies |
| Probing (§4.4) | Applies | Does not apply |

A statically provisioned stream is one whose address, reservation and forwarding entries are configured in the talker, the listener and the bridges in advance, so that it runs without waiting for MSRP. The core command and state streams of the Robotics Profile are of this kind (Robotics Profile, §6.1); where the streams of a tool that is attached to a robot while it runs are reserved with MSRP, this whole section applies to them.

Probing exists so that devices of this profile connect to devices that advertise a stream only on request. Where no such device is present, a talker still answers the probe, as IEEE 1722.1 requires of any talker, and a listener's probe has no adverse effect (informative).

### 4.1 Binding

A listener is bound to a stream once it has been told which stream one of its stream inputs receives, and has stored that. A controller binds a listener with the ACMP connect command of IEEE 1722.1 or with another binding command; a device may also be bound by its own configuration. Being bound is separate from receiving: a bound listener keeps trying to receive its stream until it is unbound.

- A bound listener shall store the talker's entity ID, the index of the talker's stream output, and the stream ID.
- A listener shall keep its bindings across restarts.
- A talker shall use the same stream ID for a stream output across restarts. The first six octets of the stream ID are the MAC address of the interface that sends the stream.

### 4.2 Talker

- A talker shall declare a Talker attribute for each stream output whose stream ID, destination address, VLAN and priority are valid. It shall declare the attribute at all times, or from the time a listener probes the stream output (§4.4) until 15 s after the last probe or the last registered Listener attribute.
- A talker shall start sending a stream when it registers a Listener Ready or Listener Ready Failed attribute for it, and shall stop when it no longer registers one. It shall not wait for an ACMP command before it starts.

A stream that is advertised but has no listener uses no bandwidth. It does use an entry in each bridge's MSRP tables, and it is declared again on every link each second, so a network with many idle stream outputs carries more MSRP traffic than one whose talkers advertise only when probed (informative).

### 4.3 Listener

- When a bound listener registers a Talker Advertise attribute with the stream ID of its binding, it shall declare a Listener Ready attribute for that stream ID. It needs no command from a controller.
- When it registers a Talker Failed attribute with that stream ID, it shall declare a Listener Asking Failed attribute.
- A listener takes the stream's destination address and VLAN from the Talker attribute, or from the talker's answer to a probe (§4.4).
- A listener shall discard AVTPDUs that do not have the format configured for its stream input.

After a restart of the talker, the listener, or both, the stream therefore resumes without a controller.

### 4.4 Probing

A probe is the ACMP CONNECT_TX command of IEEE 1722.1, sent by a listener to ask a talker for a stream's parameters. Some talkers advertise a stream only after a listener has probed it, and some listeners take the stream's parameters from the answer and not from the advertisement.

- A talker shall answer a CONNECT_TX command for a stream output with that stream's stream ID, destination address and VLAN, whether or not it is sending the stream. This lets a listener that relies on the answer connect to it.
- A bound listener that registers no Talker attribute with the stream ID of its binding should send the talker a CONNECT_TX command, and repeat it every 4 s while that remains so. This lets it receive from a talker that advertises only when probed.
- If the stream ID in the talker's answer differs from the one that the listener has stored, the listener shall store the new one.

---

## 5. Entity Model

A talker or a listener shall have an ATDECC entity (IEEE 1722.1-2021), so that a controller can discover it, read what it sends and receives, and bind its streams. A bridge that is not also a talker or a listener need not have one.

This section specifies the part of the entity model that every talker and listener shares. The profile for each kind of stream specifies the descriptors of its streams, such as units, stream ports and clusters. All clause and table numbers in this section are those of IEEE 1722.1-2021.

These requirements are a minimum. An entity may have other descriptors and respond to other commands.

### 5.1 Descriptors

| Descriptor | Requirement |
|------------|-------------|
| ENTITY (§7.2.1) | Exactly one |
| CONFIGURATION (§7.2.2) | One or more |
| STREAM_INPUT or STREAM_OUTPUT (§7.2.6) | At least one in each configuration |
| AVB_INTERFACE (§7.2.8) | At least one in each configuration, with the same index in every configuration for the same network interface |
| CLOCK_DOMAIN (§7.2.32) | At least one in each configuration |
| CLOCK_SOURCE (§7.2.9) | At least one for each clock domain: one of type INTERNAL where the configuration has a stream output, and one of type INPUT_STREAM for each stream input from which the device recovers its media clock |

The descriptors shall have the following values:

| Field | Value |
|-------|-------|
| `entity_model_id` of the ENTITY | A valid EUI-64, neither all zeros nor all ones. It shall change whenever the static part of the entity model changes, such as after a firmware update that changes it |
| `entity_capabilities` of the ENTITY | AEM_SUPPORTED, GPTP_SUPPORTED and VENDOR_UNIQUE_SUPPORTED set. CLASS_A_SUPPORTED and CLASS_B_SUPPORTED set for each SR class the device supports. AEM_PERSISTENT_ACQUIRE_SUPPORTED, GENERAL_CONTROLLER_IGNORE and ENTITY_NOT_READY clear |
| `talker_stream_sources` and `listener_stream_sinks` of the ENTITY | The largest number of streams the device can send, and can receive, at one time in any configuration |
| `interface_flags` of each AVB_INTERFACE | GPTP_SUPPORTED and SRP_SUPPORTED set |
| `buffer_length` of each STREAM_INPUT | A valid value of at least 2 126 000 ns (IEEE 1722-2016 §4.3.3) |

A device shall keep each name that a controller sets across restarts.

### 5.2 Locking

A controller locks an entity for a short sequence of commands that no other controller should interrupt.

- An entity shall implement LOCK_ENTITY (§7.4.2) for its ENTITY descriptor, with the UNLOCK flag, and shall answer NOT_SUPPORTED for any other descriptor.
- While it is locked, an entity shall refuse a command from another controller that would change its state, and shall not change that state by any other means, such as a front panel or its own application.
- A lock shall end when the locking controller unlocks the entity, after the time that §7.4.2 gives, or at a restart.
- An entity shall not answer ACQUIRE_ENTITY (§7.4.1) with SUCCESS, and should answer it with NOT_SUPPORTED.

### 5.3 Notifications

- An entity shall implement REGISTER_UNSOLICITED_NOTIFICATION (§7.4.37) and DEREGISTER_UNSOLICITED_NOTIFICATION (§7.4.38), and shall be able to register at least 16 controllers for each AVB interface. It shall answer NO_RESOURCES when it can register no more.
- When its dynamic state changes, by a command or by any other means, an entity shall send an unsolicited notification (§7.5) to each registered controller other than the one whose command made the change, each with that controller's own sequence ID.
- An entity shall send CONTROLLER_AVAILABLE (§7.4.4) to a registered controller from which it has received no command for a time of 30 s to 60 s, and shall remove a controller that does not answer.
- Registrations shall not be kept across restarts.

### 5.4 Commands

An entity shall respond to the following commands, each as IEEE 1722.1-2021 specifies:

| Command | Target and additions |
|---------|----------------------|
| ENTITY_AVAILABLE (§7.4.3) | The entity |
| READ_DESCRIPTOR (§7.4.5) | Every descriptor |
| GET_CONFIGURATION (§7.4.8) and SET_CONFIGURATION (§7.4.7) | The entity. SET_CONFIGURATION is refused with STREAM_IS_RUNNING while a stream input is bound or a stream output is streaming |
| GET_STREAM_INFO (§7.4.16) | Each stream |
| GET_NAME (§7.4.18) and SET_NAME (§7.4.17) | Every name in its descriptors |
| GET_CLOCK_SOURCE (§7.4.24) and SET_CLOCK_SOURCE (§7.4.23) | Each clock domain |
| START_STREAMING (§7.4.35) and STOP_STREAMING (§7.4.36) | Each stream input that is bound. Answered with NOT_SUPPORTED for a stream output |
| GET_AVB_INFO (§7.4.40) and GET_AS_PATH (§7.4.41) | Each AVB interface |
| GET_COUNTERS (§7.4.42) | Each AVB_INTERFACE, CLOCK_DOMAIN, STREAM_INPUT and STREAM_OUTPUT |
| GET_DYNAMIC_INFO (§7.4.76) | The entity |
| GET_MAX_TRANSIT_TIME (§7.4.78) and SET_MAX_TRANSIT_TIME (§7.4.77) | Each stream output. SET_MAX_TRANSIT_TIME is refused with STREAM_IS_RUNNING while the output is streaming |

A stream profile adds the commands of its own descriptors, such as SET_STREAM_FORMAT.

### 5.5 Profiles Query

A controller reads which tsLAN profiles a device follows through the profiles query, so that it knows which rules to apply to the device before it uses them. The pairing of audio with video in the Basic Video Profile is one such rule: it has a meaning only on a device that follows that profile.

The query is an IEEE 1722.1 AECP `VENDOR_UNIQUE_COMMAND` / `VENDOR_UNIQUE_RESPONSE` exchange (IEEE 1722.1-2021 §9.6) under the MA-S of the AVB Lite Profile, with the sub-protocol identifier `0x00B`:

| Bits  | Field | Value |
|-------|-------|-------|
| 47 to 12 | MA-S OUI | `0x8C1F6436C` |
| 11 to 0  | Sub-protocol identifier | `0x00B` |

On the wire, this identifier is encoded as the 6 bytes `8C 1F 64 36 C0 0B`.

The command and the response both begin with the following fields after `protocol_id`:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 0 | 2 | `u` (bit 15), `command_type` (bits 14 to 0) | `u` is 0; `command_type` is `0x0000`, GET_PROFILES |
| 2 | 2 | `descriptor_type` | ENTITY (`0x0000`) |
| 4 | 2 | `descriptor_index` | 0 |

The command carries no further fields. The response continues with the following fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 6 | 1 | `protocol_version` | The version of this query that the device implements: 1 |
| 7 | 1 | `entry_length` | The length of each entry in octets: 4 |
| 8 | 1 | `profile_count` | The number of entries that follow |
| 9 | 1 | reserved | 0 |
| 10 | 4 for each entry | entries | One entry for each profile the device follows |

Each entry has the following fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 0 | 1 | `profile` | The number of the profile, from the table of profile numbers in the README of the tsLAN profiles |
| 1 | 1 | `version_major` | The first number of the version of the profile that the device was built to |
| 2 | 1 | `version_minor` | The second number of that version |
| 3 | 1 | `flags` | Bit 0 TALKER, bit 1 LISTENER, bit 2 CONTROLLER, bit 3 BRIDGE: the device follows the profile in that role. Bit 7 DRAFT: that version of the profile was a draft. Bits 4 to 6 are zero |

- An entity shall answer the query. It shall list each tsLAN profile that it follows, once each and in ascending order of profile number. A device that meets this profile therefore lists it.
- An entity shall list a profile only if it meets every mandatory requirement that the profile has for each role it flags. A device that follows a profile which builds on another, as the Extended Video Profile builds on the Basic Video Profile, lists both.
- A profile may have roles of its own, such as an access point. The entry then flags those of the four roles above that the device also has, and the profile's own query gives the rest.
- The response states what the device was built to do. It shall not change while the device runs.
- A response's `status` shall take the values of IEEE 1722.1-2021 Table 7-141, under the same names. The values used are SUCCESS, and NO_SUCH_DESCRIPTOR for a descriptor other than the ENTITY.
- A controller shall ignore an entry whose profile number it does not know, and shall use `entry_length` to find each entry. The `protocol_version` field counts changes to this query, and is separate from the version of this profile. A later version only adds fields at the end of an entry or of the response.

A response states what the device claims, and does not show that the device was tested or certified. A device that does not yet meet this profile does not list it, so its response may have no entries (informative).

---

## 6. Core Requirements That Are Often Missed (informative)

The IEEE standards already contain the following requirements. This profile adds nothing to them. They are listed because devices that miss them fail in the same ways as devices that miss §2 to §4.

| Requirement | Source |
|-------------|--------|
| A port sets `asCapable` to FALSE when the measured link delay exceeds 800 ns on 100BASE-TX and 1000BASE-T. On fiber links, the threshold is disabled by default | IEEE 802.1AS-2020 Table 11-1 |
| A port does not treat a link as `asCapable` while it receives more than one response to a `Pdelay_Req`, or a response from itself | IEEE 802.1AS-2020 §11.2.2 |
| The PTP Instance that synchronizes a talker is grandmaster capable | IEEE 802.1BA, basic support for streams in talkers |
| A grandmaster-capable device that can be switched off at any time has a default `priority1` of 248, so that it does not outrank network infrastructure | IEEE 802.1AS-2020 Table 8-1 |
| SR Class A uses priority 3, SR Class B uses priority 2, and the default stream VLAN is 2 | IEEE 802.1Q-2022 §34.5 and Table 9-2 |
| A talker allocates its stream destination addresses with MAAP and, when it checks for conflicts, compares all 48 bits of each address | IEEE 1722-2016 Annex B |
| The SR classes share one limit on a port: by default, 75% of the port's rate in total. The highest class may reserve up to 75%, and each lower class may reserve what the classes above it leave unused. A bridge does not give each class its own 75% | IEEE 802.1Q-2022 §34.3.1 |
| A port that is not `asCapable` is a boundary of the SRP domain, and Talker Advertise declarations through it become Talker Failed | IEEE 802.1BA |
| At a boundary port of the SRP domain, a bridge regenerates the priority of received frames that use an SR class's priority to priority 0, so that traffic from outside the domain cannot use a reservation | IEEE 802.1Q-2022 §6.9.4 and Table 6-5 |

---

## 7. Conformance

In the Status column, M is mandatory, R is recommended and O is optional.

| ID | Requirement | Status | Reference |
|----|-------------|--------|-----------|
| | **All devices** | | |
| CORE-01 | Sends `Pdelay_Req` within the interval limits at the default interval, and lengthens its Pdelay interval to no more than 1 s | M | §2.2 |
| CORE-02 | In domain 0, sends Announce and Sync within the interval limits, and times out within the timeout limits | M | §2.3 |
| CORE-03 | Sets `asCapable` to TRUE after 2 to 5 successful Pdelay exchanges | M | §2.2 |
| CORE-04 | Sends `Pdelay_Resp` within 15 ms | M | §2.2 |
| CORE-05 | Keeps `asCapable` TRUE for a measured link delay between −80 ns and 0 ns | M | §2.2 |
| CORE-06 | Stops sending `Pdelay_Req` after three successive requests answered by more than one clock identity, counted over at least 3 s at a Pdelay interval shorter than 1 s, or falls back to AVB Lite | M | §2.2 |
| CORE-34 | Resumes sending `Pdelay_Req`, after stopping for several responders, when the link goes down and comes up, when the port is disabled and enabled, or after 5 minutes | M | §2.2 |
| CORE-35 | Keeps `asCapable` TRUE when responses arrive later than 10 ms but before its next `Pdelay_Req` | R | §2.2 |
| | **Device that takes part in stream reservation** | | |
| CORE-07 | Keeps its MRP timers within the limits | M | §3.1 |
| CORE-08 | Sends the EndMark as `0x0000` where padding follows the MRPDU | M | §3.1 |
| CORE-09 | Splits its declarations among several MRPDUs when they do not fit in one | M | §3.1 |
| CORE-10 | Uses a LeaveTime of 5 s together with the immediate Leave for Talker and Listener attributes, or the LeaveTime of IEEE 802.1Q without it; never applies an immediate Leave to a Domain attribute | M | §3.1 |
| CORE-11 | Discards everything that follows an invalid field in an MRPDU | M | §3.1 |
| CORE-12 | Sends MSRP Domain declarations whatever the state of gPTP | M | §3.2 |
| CORE-44 | Uses the LeaveTime of 5 s together with the immediate Leave for Talker and Listener attributes | R | §3.1 |
| | **Talker and Listener** | | |
| CORE-13 | Declares an MSRP Domain for each SR class it supports, with that class's default values, and adopts the values that it receives | M | §3.2 |
| CORE-36 | If it has a media clock, holds it for at least 5 s without losing samples | R | §2.3 |
| | **Talker** | | |
| CORE-14 | Sets the `tu` bit as IEEE 1722 specifies | M | §2.3 |
| CORE-15 | Joins a stream's VLAN through MVRP before sending the stream | M | §3.3 |
| CORE-16 | Declares each stream with its largest AVTPDU and its frames per class measurement interval, and shapes each stream and each SR class | M | §3.4 |
| CORE-17 | Keeps the same stream ID for a stream output across restarts | M | §4.1 |
| CORE-18 | Advertises each valid stream at all times, or from the time it is probed | M | §4.2 |
| CORE-19 | Starts sending on a registered Listener Ready, with no ACMP command, and stops when none remains | M | §4.2 |
| CORE-20 | Answers CONNECT_TX with the stream's parameters | M | §4.4 |
| CORE-37 | Keeps the `tu` bit set for 0.25 s after a change of grandmaster | R | §2.3 |
| CORE-38 | Computes each stream's bandwidth as §3.4 specifies, with the 68-octet minimum and, for a stream paced by a media clock, the extra octet | M | §3.4 |
| | **Listener** | | |
| CORE-21 | Declares each VLAN of its bound streams through MVRP | M | §3.3 |
| CORE-22 | Stores its bindings and keeps them across restarts | M | §4.1 |
| CORE-23 | Declares Listener Ready on a matching Talker Advertise, with no command from a controller | M | §4.3 |
| CORE-24 | Discards AVTPDUs that do not have the configured format | M | §4.3 |
| CORE-25 | Probes a talker whose stream it does not see advertised | R | §4.4 |
| CORE-39 | If it recovers a media clock from a stream, lets the media clock run free while `tu` is set and for a time after it is cleared | R | §2.3 |
| CORE-40 | Declares Listener Asking Failed on a matching Talker Failed | M | §4.3 |
| CORE-41 | Stores the stream ID from the talker's answer to a probe where it differs from the one it has stored | M | §4.4 |
| | **Device that uses a Working Clock** | | |
| CORE-26 | Keeps domain 1 undisturbed by steps, rate changes and grandmaster changes in domain 0 | M | §2.1 |
| CORE-27 | Supports an `initialLogPdelayReqInterval` of `-5` on each port that carries domain 1 | M | §2.2 |
| CORE-28 | Runs domain 1 with `externalPortConfigurationEnabled` TRUE and fixed port roles | M | §2.4 |
| CORE-29 | Supports `initialLogSyncInterval` values of `-7` and `-6` in domain 1 | M | §2.4 |
| CORE-30 | As the Working Clock grandmaster, never steps while the clock is in use, changes its rate by no more than 1 ppm over any 1 s, and stays within ±100 ppm of nominal | M | §2.4 |
| CORE-31 | Sets `asCapable` to TRUE after 2 successful Pdelay exchanges on each port that carries domain 1 | M | §2.2 |
| CORE-32 | As an endpoint, checks each domain 1 Sync for plausibility, enters holdover after `syncReceiptTimeout` Sync intervals, counts the holdover time from the last valid Sync, and indicates holdover and loss of the clock | M | §2.4 |
| CORE-33 | If it has an ATDECC entity, answers GET_WORKING_CLOCK_STATUS for each interface that carries domain 1 | R | §2.5 |
| CORE-42 | As a talker of a stream whose timestamps are in Working Clock time, sets the `tu` bit while it is in holdover and after any discontinuity of the Working Clock | R | §2.4 |
| CORE-43 | If it answers GET_WORKING_CLOCK_STATUS, sets at most one of LOCKED, HOLDOVER and LOST, and none of them as grandmaster; and returns NOT_IMPLEMENTED when it has no Working Clock status to give and NO_SUCH_DESCRIPTOR for an interface that the entity does not have | M | §2.5 |
| | **Talker and Listener: ATDECC entity** | | |
| CORE-45 | Has an ATDECC entity with one ENTITY, and in each configuration at least one stream, one AVB_INTERFACE with the same index in every configuration, one CLOCK_DOMAIN and a CLOCK_SOURCE for each clock domain | M | §5.1 |
| CORE-46 | Sets the `entity_model_id`, `entity_capabilities`, stream counts, `interface_flags` and `buffer_length` of §5.1, and changes the `entity_model_id` when the static model changes | M | §5.1 |
| CORE-47 | Keeps each name that a controller sets across restarts | M | §5.1 |
| CORE-48 | Implements LOCK_ENTITY for its ENTITY descriptor with the UNLOCK flag, and while locked refuses changes from other controllers and makes none by other means | M | §5.2 |
| CORE-49 | Does not answer ACQUIRE_ENTITY with SUCCESS | M | §5.2 |
| CORE-50 | Answers ACQUIRE_ENTITY with NOT_SUPPORTED | R | §5.2 |
| CORE-51 | Registers at least 16 controllers for each AVB interface for unsolicited notifications, answers NO_RESOURCES when it can register no more, and keeps no registration across restarts | M | §5.3 |
| CORE-52 | Sends an unsolicited notification to each registered controller, other than the one that made the change, when its dynamic state changes | M | §5.3 |
| CORE-53 | Sends CONTROLLER_AVAILABLE to a registered controller that has been silent for 30 s to 60 s, and removes one that does not answer | M | §5.3 |
| CORE-54 | Responds to the commands of §5.4, refusing SET_CONFIGURATION and SET_MAX_TRANSIT_TIME with STREAM_IS_RUNNING while a stream is in use, and START_STREAMING and STOP_STREAMING on a stream output with NOT_SUPPORTED | M | §5.4 |
| CORE-55 | Answers GET_PROFILES with one entry for each tsLAN profile it follows, each with the version it was built to, its roles and the DRAFT flag, and lists a profile only if it meets every mandatory requirement of that profile for those roles | M | §5.5 |

---

## 8. Comparison with the IEEE Standards (informative)

The last column notes where a requirement of §2 to §5 goes beyond, narrows or departs from IEEE 802.1AS-2020, IEEE 802.1Q-2022, IEEE 802.1BA, IEEE 1722-2016 or IEEE 1722.1-2021; "None" means that it lies within what those standards specify or allow.

| Requirement | Section | Interaction with IEEE standards |
|-------------|---------|---------------------------------|
| Two gPTP domains, with domain 1 undisturbed by domain 0 | §2.1 | None. Multiple domains are part of IEEE 802.1AS-2020 |
| `Pdelay_Req` interval of 900 ms to 1500 ms | §2.2 | Narrower. IEEE 802.1AS asks only that the mean interval, and 90% of the intervals, lie within ±30% |
| Fast start at 31.25 ms, and a Pdelay interval lengthened to at most 1 s | §2.2 | None. Uses the interval settings and signaling of IEEE 802.1AS |
| `asCapable` after 2 to 5 Pdelay exchanges | §2.2 | Addition. IEEE 802.1AS §11.2.2 gives the conditions but no number of exchanges |
| `Pdelay_Resp` within 15 ms, and late responses tolerated | §2.2 | Relaxes the 10 ms that IEEE 802.1AS B.2.3 recommends |
| Link delay of −80 ns to 0 ns tolerated | §2.2 | Addition. IEEE 802.1AS does not address a negative link delay |
| Pdelay stopped after three requests with several responders, and resumed on link-up, on port enable or after 5 minutes | §2.2 | Addition. IEEE 802.1AS sets `asCapable` to FALSE but keeps sending requests |
| Announce and Sync interval limits | §2.3 | Narrower than the ±30% of IEEE 802.1AS |
| Receipt timeout limits | §2.3 | Allows a timeout up to 50% longer than three intervals |
| Talker sets the `tu` bit, for 0.25 s after a change of grandmaster | §2.3 | None. IEEE 1722 defines the bit and leaves the duration open |
| Listener lets its media clock run free around `tu` | §2.3 | None |
| Media clock holdover of 5 s | §2.3 | None |
| Listener of a stream without a media clock treats timestamps as uncertain | §2.3 | None |
| Bridge propagates a change of grandmaster within 50 ms, with an immediate Announce | §2.3 | Addition. IEEE 802.1AS sends Announce at its interval |
| Working Clock with fixed port roles | §2.4 | None. Uses external port configuration (IEEE 802.1AS §10.3.1) |
| Working Clock Sync at 7.8125 ms or 15.625 ms | §2.4 | None. Shorter than the default, within the range IEEE 802.1AS allows |
| Working Clock grandmaster never steps, with rate limits | §2.4 | Addition. IEEE 802.1AS limits frequency offset (B.1.1) but not steps or the rate of change |
| Plausibility check, holdover and loss of the Working Clock | §2.4 | Addition. The holdover time is counted from the last valid Sync |
| Working Clock status query | §2.5 | Addition. A vendor-unique IEEE 1722.1 exchange; IEEE 802.1AS defines no such query |
| MRP timer limits | §3.1 | Adds tolerances to the defaults of IEEE 802.1Q Table 10-7 |
| LeaveTime of 5 s with an immediate Leave | §3.1 | Departs from IEEE 802.1Q Tables 10-7 and 10-4 where a device follows the recommendation |
| Declarations split among several MRPDUs | §3.1 | None |
| EndMark of `0x0000` before padding | §3.1 | Narrows a choice that IEEE 802.1Q §10.8.1.2 allows |
| Part of a malformed MRPDU may be processed | §3.1 | Relaxes IEEE 802.1Q §10.8.3.3, which requires the whole PDU to be discarded |
| Domain declared for each SR class after link-up, neighbor's values adopted, whatever the state of gPTP | §3.2 | Addition. IEEE 802.1Q gives defaults for Classes A and B only; the Class C defaults are tsLAN's |
| Talker joins the stream's VLAN through MVRP before sending | §3.3 | Stricter. IEEE 802.1BA leaves MVRP optional for talkers |
| Listener declares the VLANs of its streams through MVRP | §3.3 | None. IEEE 802.1BA requires it |
| TSpec from the largest AVTPDU and the frames per class measurement interval | §3.4 | None |
| Each stream and each SR class shaped, with the bandwidth calculation | §3.4 | Adds the extra octet and the 68-octet minimum to the calculation of IEEE 802.1Q §34.4 |
| Bridge reserves at least the calculated bandwidth | §3.4 | A bridge reserves slightly more than IEEE 802.1Q §34.4 gives |
| Bindings kept across restarts, and a stable stream ID | §4.1 | None. IEEE 1722.1 does not require either |
| Talker advertises at all times, or from the time it is probed | §4.2 | None. Advertising at all times is plain MSRP |
| Talker starts sending on a registered Listener Ready, with no ACMP command | §4.2 | None. IEEE 1722.1 lets a talker start on a connect command instead |
| Listener declares Listener Ready from the advertisement alone, and Listener Asking Failed on a Talker Failed | §4.3 | None |
| Listener discards AVTPDUs of another format | §4.3 | None |
| Talker answers a probe, and a listener sends one every 4 s when it sees no advertisement and stores the stream ID from the answer | §4.4 | None. The command is CONNECT_TX of IEEE 1722.1 |
| Every talker and listener has an ATDECC entity | §5 | Addition. IEEE 802.1BA does not require IEEE 1722.1 |
| One ENTITY, with the descriptors and field values of §5.1 | §5.1 | Narrows IEEE 1722.1, which leaves the capability bits and the `buffer_length` to the device |
| Locking only, with no acquisition | §5.2 | Narrows IEEE 1722.1, which also provides ACQUIRE_ENTITY |
| At least 16 registered controllers, and a check that each is still present | §5.3 | Goes beyond IEEE 1722.1, which sets no number and no check |
| The commands of §5.4 | §5.4 | Narrows IEEE 1722.1, in which most of these commands are optional |
| Profiles query | §5.5 | Addition. A vendor-unique IEEE 1722.1 exchange; IEEE 1722.1 has no field for the profiles of another body |
