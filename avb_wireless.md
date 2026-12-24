# AVB Wireless Profile

A profile for extending AVB and AVB Lite media streaming across an IEEE 802.11 hop: a wireless access point acting as a bridge to a wired AVB or AVB Lite domain, and Wi-Fi station endpoints acting as talkers and listeners.

Version: 1.0-draft

---

## 1. Scope

This profile covers a single 802.11 infrastructure hop: one access point that is also an AVB (or AVB Lite) bridge on its wired port, and the stations associated with it. It defines how stations obtain the network's time, how streams are addressed over the air, which streams are admitted, and how controllers discover and monitor the wireless hop:

1. **Time synchronization** (§2), in one of two modes. Mode A, the preferred mode, is IEEE 802.1AS-2020 §12: gPTP over Fine Timing Measurement (FTM) or Timing Measurement (TM), with the §12.7 element carried in those frames. Mode B is supported as an interim carrier for platforms whose Wi-Fi stacks cannot place that element in those frames. In Mode B, the access point's beacons carry the grandmaster's time, mapped to the access point's TSF, and FTM measures only the link delay.
2. **Unicast stream translation** (§3), because, in both directions, 802.11 delivers group addressed frames roughly an order of magnitude more slowly than individually addressed frames.
3. **Admission** (§4), which counts frames as well as bandwidth, treats Class B as the hop's primary class, and admits Class A only on an access point that can carry it, and only if a controller allows it.
4. **Discovery and status** (§5): a status query that tells controllers which interfaces are wireless, which access point a station is associated with, and the state of the hop's link and time synchronization.

The access point, as a bridge, and the stations, as talkers and listeners, shall meet the AVB Core Profile. This profile specifies where the wireless hop differs from it: how time crosses the hop (§2), and the MRP timers of the wireless port (§4).

Mode B and unicast translation are interim measures. When a platform exposes the standard carriers (IEEE 802.1AS-2020 §12 over FTM or TM, and IEEE 802.11aa GCR/DMS for group delivery), implementations should migrate to them. The wire formats are chosen so that migration changes the carrier but not the payload.

Class B is the wireless hop's primary class: formats sized for Class B use half as many frames as formats sized for Class A (§4). IEEE 802.1BA excludes Class A over 802.11 media, whose latency cannot meet Class A's 2 ms bound. This profile nevertheless admits Class A as an exception, on an access point that can carry it and only if a controller allows it, so that talkers that send only Class A can reach stations (§4).

---

## 2. Time Synchronization

### 2.1 Two Modes

A station shall recover grandmaster time in one of two modes, never in both at once. Mode A is preferred; Mode B is supported for platforms that cannot run Mode A:

| | Mode A, 802.1AS over FTM or TM | Mode B, beacon carrier |
|---|---|---|
| Grandmaster time | Carried in the IEEE 802.1AS-2020 §12.7 element in the access point's FTM or TM frames (§2.3) | Carried in the access point's beacons, mapped to the access point's TSF (§2.4) |
| FTM or TM | Carries time and measures the link delay | FTM measures the link delay only |
| Platform needs | Vendor elements in FTM or TM frames, and a mapping, made in hardware, from the counter that their timestamps use to gPTP time | Writable vendor elements in Beacon and Probe Response frames |
| IEEE 802.1AS port | Yes, with asCapable set as IEEE 802.1AS-2020 §12.4 specifies | No: asCapable is FALSE (§2.4) |
| Typical accuracy | Within about a microsecond | About a millisecond, limited by the gap between the access point's captures of its two clocks |

The two modes cannot be combined by converting FTM timestamps to grandmaster time through the beacon's TSF mapping. FTM's `t1` and `t4` are taken from the responder's FTM counter, which counts in picoseconds, is 48 bits wide on the wire, and wraps every 281.475 s. The TSF is a different clock with a different epoch. A station that treated the two as one clock was in error by 47,243 s once the TSF grew past the FTM counter's range. FTM's `t1` can be converted to grandmaster time only through the IEEE 802.1AS-2020 §12.7 element in the FTM frame itself, or through a mapping from gPTP time to the FTM counter made in hardware at the access point. That is Mode A.

### 2.2 Announce and Signaling, Both Modes

Neither the beacon element nor FTM carries the grandmaster's priority, clock quality or `stepsRemoved`. The access point shall send IEEE 802.1AS-2020 §12.2 Announce messages, individually addressed, and gPTP-capable Signaling messages to each associated station. It shall process the message interval request TLV in each station's Signaling as IEEE 802.1AS-2020 §12.8.2 specifies: for `logTimeSyncInterval`, -3 is the default, 127 means stop, 126 means the initial value, -128 means no change, and unsupported values are ignored; `logLinkDelayInterval` is sent as -128 and ignored on 802.11. In Mode B, every station receives the same beacon element, so the element cannot follow any one station's request. The access point shall apply a station's request only to what it sends to that station, and a station that has asked the access point to stop shall ignore the beacon element. A station sends standard Signaling and needs no custom frames or elements of its own.

### 2.3 Mode A: 802.1AS over FTM or TM

Mode A is IEEE 802.1AS-2020 §12, running over Fine Timing Measurement or, if both ends support it, over Timing Measurement (IEEE 802.1AS-2020 §12.3). The access point shall fill the §12.7 element in its FTM or TM frames from a coherent snapshot taken in its transmit path, without blocking. Over TM, asCapable does not depend on burst parameters (IEEE 802.1AS-2020 §12.4 c) 1)). Implementations running over FTM identified the following points:

- **Timestamps.** All four timestamps are in picoseconds. `t1`, the departure of the FTM frame, and `t4`, the arrival of its acknowledgement, are taken from the responder's FTM counter, which is 48 bits wide on the wire. They shall be compared and subtracted modulo 2^48; otherwise a wrap of the counter looks like a step backward. `t2` and `t3` are taken from the initiator's counter.
- **Pairing.** The Follow_Up in the element describes `t1` of the previous measurement, with `correctionField` = rateRatio × (`t1` − the upstream transmit time) + the upstream correction (IEEE 802.1AS-2020 §12.5.1.4.6). The Follow_Up is paired with its measurement by the FTM dialog token; its `sequenceId` is taken from the port's own counter.
- **The station's reference.** The station pairs `preciseOriginTimestamp` + `correctionField` + (RTT ÷ 2) × rateRatio with its local `t2`.
- **Round trip.** The neighbor rate is derived from the first and last `t1` of a burst against the corresponding `t2`. RTT = (`t4` − `t1`) − (`t3` − `t2`) × rate, which also corrects the turnaround time for the relative rate of the two clocks (−53 ppm over a 104 µs turnaround is −5.5 ns). The quartet with the lowest RTT is used. An entry is discarded if its RTT is below zero or above 2 µs, if its response or turnaround time is above 1 ms, or if it has no single matching element.
- **Mapping at the access point.** The access point's FTM counter shall be mapped to its gPTP time with hardware precision. In an access point with gPTP and the radio on separate chips, a mapping made by message round trip left about 6.4 ms of ambiguity. A shared hardware edge was needed: a PTP pulse latched by the radio.
- **Burst parameters.** IEEE 802.1AS-2020 §12.6 requires the station to ask for one burst per request, of three frames, or of two frames on a retry (Table 12-2), with a Burst Duration and Min Delta FTM that depend on the sync interval: 64 ms and 10 ms at the default of log -3 (Table 12-3). This profile recommends shorter values (see the next point). If a platform grants other parameters, such as one burst of eight frames every 125 ms with frames 2 ms apart, stations may use them as an interim measure. An FTM link is asCapable only when three- or two-frame bursts are granted (IEEE 802.1AS-2020 §12.4), so with larger bursts asCapable stays FALSE. Implementations should report the granted parameters and the reason asCapable is FALSE (§5).
- **Burst sizing against responder capacity.** A station whose `currentLogSyncInterval` is above -5, such as one at the default of -3, should request the Burst Duration and Min Delta FTM that IEEE 802.1AS-2020 Table 12-3 gives for log -5: 16 ms and 2.5 ms. If the access point answers with Request incapable, which forbids repeating the same request but not making a different one (IEEE 802.11-2020 Table 9-278), the station requests the values for its own sync interval. This departs from IEEE 802.1AS-2020 §12.6, which ties both parameters to `currentLogSyncInterval`. Only the station can make this change, because a responder may grant no Min Delta FTM shorter than the one requested (IEEE 802.11-2020 §11.21.6.3). The burst stays at three frames, or two on a retry, so asCapable is unaffected (IEEE 802.1AS-2020 §12.4). Each session occupies the responder for less time, so one access point can serve more stations: three stations at log -3 need 24 sessions a second. A reference implementation's responder served at least 29 sessions a second with log -5 sizing, against about 18 with log -3 sizing, at the same accuracy against wired gPTP (mean +13 ns and standard deviation 32 ns, against −20 ns and 33 ns), and three stations at 8 sessions a second each kept 97 to 99% of their sync intervals (informative).
- **Comebacks and re-phasing.** A responder that is busy with one station's burst may refuse another station's request with Request failed and a wait time in whole seconds (IEEE 802.11-2020 Table 9-278). At log -3, one second is eight sync intervals, so a refused station that resumes a fixed schedule returns at the same point in the schedule at which it was crowded out, and is refused again. In a reference implementation, one station was shut out for 25 to 88 s (informative). After a refused or failed session, or a session that took more than two sync intervals, a station should, once any wait time set by the responder has passed, restart its schedule after a random delay of up to one sync interval. A station should also start its first session at a random point in the sync interval. This works only if every station on the access point does it: a station that re-phases while the others keep a fixed schedule takes one of their slots.
- **Channel width.** The access point shall keep a fixed channel width. A responder that recalibrated when the channel width changed introduced a 12.5 ns step in the round trip.

With a reference implementation, the once-a-second pulses that the bridge and the station each raise on the gPTP second were typically within 1 µs of each other (95% within 0.48 to 0.88 µs, worst 1.06 µs), and within −480 to +643 ns while a Class B stream at 4000 frames a second was being carried. The implementation recovered in about 1 s after losing Sync, 2 s after a reset, and 8 s after losing Announce. These figures are informative, not bounds.

### 2.4 Mode B: Beacon Carrier

A Mode B station's Wi-Fi port is not an IEEE 802.1AS port, because its time comes from this profile rather than from IEEE 802.1AS-2020 §12. The station shall therefore report asCapable FALSE for the port in GET_AVB_INFO, and GET_WIRELESS_STATUS (§5) shows the mode and whether the station's time is locked.

#### 2.4.1 The Beacon Time Element

The access point shall publish one 802.11 Vendor Specific element in its Beacon and Probe Response frames:

| Field | Width | Value |
|-------|-------|-------|
| Element ID | 1 byte | 221 |
| Length | 1 byte | 90, or 92 with the capture bracket |
| Organization identifier and sub-ID | 6 bytes | `8C:1F:64:36:C0:06`: the MA-S `8C-1F-64-36-C` in the first 36 bits and the AVB Wireless sub-ID `0x006` in the last 12, built in the same way as the profile family's other identifiers |
| Follow_Up | 76 bytes | The content of the IEEE 802.1AS-2020 §12.7 element: the PTP common header, `preciseOriginTimestamp`, and the Follow_Up information TLV |
| AP TSF | 8 bytes | The access point's TSF in microseconds, unsigned, little-endian |
| Capture bracket | 2 bytes, optional | The time between the two captures in microseconds, unsigned, little-endian; `0xFFFF` when not known |

In the beacon element, `preciseOriginTimestamp` plus `correctionField` give the grandmaster's time at the instant the access point sampled its TSF, not at the departure of an FTM or TM frame as in IEEE 802.1AS-2020 §12.7. The Follow_Up's other fields keep their §12.7 meaning. The access point shall sample the gPTP time and the TSF as nearly simultaneously as the platform allows. Any residual gap should be one-sided, with the gPTP time sampled first, so that stations can track the envelope of the samples (§2.4.3). The time at which the beacon is transmitted does not matter, because the station's TSF follows the access point's TSF through each beacon's Timestamp field. If the platform installs vendor elements through an API call, both values shall be refreshed in the same call, so that a beacon never pairs the gPTP time from one refresh with the TSF from another. An access point whose gPTP and radio are on separate chips does not learn the size of the gap until the element is installed, so it normally omits the capture bracket.

Platforms that model a vendor element as a 3-octet OUI followed by a type octet see this element as OUI `8C:1F:64`, type `0x36`, and data starting with `C0 06`. Stations shall match on all three.

The access point shall refresh the element from its own gPTP state at its Sync interval of 125 ms, without blocking its wired gPTP: a refresh that stalls the Pdelay exchange on the wired port causes that port to lose asCapable. The access point shall keep `gmTimeBaseIndicator` and `lastGmPhaseChange` in the TLV current, so that stations see a change of grandmaster rather than inferring one from a jump.

Earlier drafts published the IEEE 802.1AS-2020 §12.7 element unchanged, with the TSF in a second element (`8C:1F:64` subtype `0x01`), and a first implementation combined the two as `8C:1F:64` subtype `0x00`. Because `8C-1F-64` is the IEEE block shared by every MA-S assignment within it, the identifier now carries the full MA-S and a sub-ID, as the other identifiers in this profile family do. Stations may accept the earlier forms during migration.

#### 2.4.2 Link Delay by FTM

If the access point runs an FTM responder (§2.5), the station measures the link delay with FTM, for example with a burst of 16 frames every 200 ms. In Mode B, FTM timestamps shall never be used as time samples.

- At distances below about a metre, the true round trip is about zero, and the computed round trip is at or below zero. A link delay clamped to zero in this case is acceptable.
- A small negative round trip can arrive as a two's complement value in an unsigned field. The station shall filter on the signed value being positive, not on the value being neither zero nor all ones.
- An invalid measurement shall never be used as a sample. On any other failure, the station shall keep the last good link delay.

Without FTM, the station assumes a fixed link delay. Sub-microsecond phase accuracy is then not to be expected.

#### 2.4.3 Station Recovery

1. The station derives the rate from its own TSF, which it reads locally and which its hardware keeps locked to the access point's TSF through the Timestamp fields of beacons.
2. Each beacon element gives an offset `O = gPTP_marker - TSF_marker × 1000 + link_delay`, in nanoseconds, where `gPTP_marker` is the element's `preciseOriginTimestamp` plus `correctionField`, and `TSF_marker` is the element's AP TSF. Grandmaster time is then `O_filtered + STA_TSF_now × 1000`.
3. Beacons are sent every 102.4 ms, while the element is refreshed every 125 ms, so about a fifth of beacons repeat the previous element. The station shall deduplicate elements on `preciseOriginTimestamp`, because processing a repeated element a second time aliases the rate. Some Wi-Fi stacks pass a station only some of its access point's beacons, whichever way the station reads them: on one platform, one beacon in ten, or about one a second. Between elements, the rate still comes from the TSF, which the hardware keeps locked through every beacon, so recovery works at that reduced rate; the reference figures below were measured at it. §2.6 accordingly sets the length of a Mode B station's windows from the rate at which its elements arrive.
4. The access point's capture gap is one-sided, so the station shall track the upper envelope of `O` rather than its mean, which lies tens of milliseconds below the true offset.
5. On a change of `gmTimeBaseIndicator`, the station shall apply `lastGmPhaseChange` to its offset if that phase change is known and small, that is, within the step thresholds of its envelope tracker, and shall acquire again only on a large or unknown step. An access point that briefly loses its upstream time source becomes its own grandmaster and then reverts, while its clock continues to run, so a brief change of this kind does not cause a loss of lock.

An example envelope tracker (informative), as used by a reference implementation: acquire with 16 samples of peak hold, followed by one step; then rise toward higher samples by at most 0.4 ms per sample, and otherwise decay by 0.1 ms per sample; step again on an upward jump of more than 100 ms, or when eight samples in a row are more than 350 ms down. With an access point whose gPTP and TSF are on separate chips, this tracker locked about 28 s after association, with its own servo error at a median of 0.53 ms, 95% within 1.45 ms and 99% within 1.85 ms, and its rate within ±10 ppm. An access point that samples both clocks on one chip should do much better.

### 2.5 Access Point Requirements

The access point shall:

1. Run an FTM responder on its access point interface and set the FTM Responder Extended Capability.
2. Keep a fixed channel width.
3. Send individually addressed Announce and gPTP-capable Signaling to each station (§2.2).
4. In Mode A, fill the IEEE 802.1AS-2020 §12.7 element in its FTM or TM frames from a coherent snapshot, map the counter that their timestamps use to gPTP time in hardware, and, over FTM, grant both the burst parameters of IEEE 802.1AS-2020 §12.6 (Tables 12-2 and 12-3) and those for log -5 (§2.3), reporting the parameters it grants.
5. In Mode B, publish the beacon time element (§2.4.1) and refresh it without blocking its wired gPTP.

### 2.6 Station Behavior, Both Modes

- **Power save.** A station shall stay in active mode while it is synchronized or streaming, because power save drops beacons and FTM frames, and the radio's clock may not be readable while the radio sleeps.
- **A new time source.** A new BSSID is a new time source, and so is the access point's TSF going backward by more than a second on three beacons in a row, which indicates an access point reset. When it detects a new time source, the station shall discard its markers and fits, and acquire again. The TSF is a 64-bit count of microseconds and does not wrap in practice.
- **Locked and holdover.** A station's time is locked once three conditions hold: the station has finished acquiring, its servo has converged by its own measure, and it has applied a time element recently. In Mode A, "recently" means within the last three Sync intervals (375 ms at log -3). In Mode B, it means within the last three intervals between the elements that reach the station, as the station measures them: about 375 ms if its stack passes every beacon, and about 3 s if its stack passes one in ten (§2.4.3). A Mode B port is not an IEEE 802.1AS port (§2.4), so the IEEE 802.1AS syncReceiptTimeout does not govern it. A station is holding over when its time was locked but it has applied no time element within that window. In Mode B, acquiring ends with the first step after the envelope tracker's peak hold (§2.4.3).
- **Until locked.** A station shall not present media until its time is locked: a listener mutes, and a talker either holds off sending or sends with presentation times marked invalid (`tv` 0). On loss of lock, the station shall gate its media again.

### 2.7 Migration

When a platform can place vendor elements in FTM or TM frames and map the counter that their timestamps use to gPTP time in hardware, it moves from Mode B to Mode A and may stop publishing the beacon time element. Parsers shall treat the beacon element as optional from the start.

---

## 3. Stream Transport Addressing over Wi-Fi

802.11 penalizes group addressed data frames in both directions. On the downlink, they are buffered to the DTIM beacon cycle and are neither acknowledged nor retried (IEEE 802.11 10.3.6). On the uplink, embedded drivers commonly throttle them, regardless of what the standard allows. Measured on a representative embedded platform with 234-byte stream frames, group addressing delivered roughly 400 packets per second downlink and 320 uplink, against 8300 and 4800 with individual addressing. The group addressed rates are below the 4000 packets per second that one Class B stream requires. WLAN vendors convert multicast to unicast for this reason, and RFC 9119 documents the problem as inherent to 802.11.

The rules below give behavior equivalent to DMS, but they are not IEEE 802.11 DMS: DMS wraps the group addressed MSDU in an individually addressed A-MSDU and is negotiated with Action frames. If 802.11aa DMS/GCR is available, it satisfies this section.

### 3.1 General Rule

Stream data frames on the WLAN shall be individually addressed in both directions. This does not affect stream identity: the AVTP `stream_id` is carried in every stream AVTPDU (IEEE 1722 4.4.4.8) and remains the stream's identity end to end. The destination MAC address on the wireless hop is only transport addressing, exactly as in AVB Lite unicast transport.

### 3.2 Bridge (AP) Downlink Translation

For streams flowing from the wired side to the wireless side, the bridge shall re-address each stream frame from its advertised (group) destination address to the individual address of the listening station:

1. The mapping is derived entirely from SRP state that the bridge already holds. The Talker Advertise maps `stream_id` to the advertised destination address, and the Listener Ready received on the wireless port maps `stream_id` to the declaring station's MAC address, which is taken from the MRPDU source address because the Listener attribute itself carries only a StreamID. IEEE 802.1Q 35.2.2.8.3 guarantees one stream per destination address, so the advertised DA is a valid lookup key at forwarding time.
2. SRP and ATDECC state on the wired side is not modified. Upstream devices continue to see the advertised MAAP destination address, together with the stream's ID and VLAN ID.
3. Multiple wireless listeners on one stream each receive their own unicast copy, up to a fan-out limit defined by the bridge. Beyond that limit, the bridge shall not switch to group addressing on the wireless port, because doing so would reduce delivery to every listener below a single stream's rate. Additional listeners are not served, and the condition should be made observable (§5).
4. A group addressed stream frame with no resolved listener mapping may be forwarded unchanged as a compatibility fallback.

### 3.3 Wireless Talker Targeting

A station acting as a talker shall address its stream frames as follows:

1. **In SRP and ATDECC declarations**, the talker shall advertise a normal MAAP-allocated (or locally administered) multicast destination address. A station's globally administered factory MAC address is not a legal SRP `destination_address` (802.1Q 35.2.2.8.3 permits only multicast or locally administered addresses), and wired listeners and bridges must continue to see the advertised DA.
2. **On the air**, the talker shall transmit stream frames individually addressed to a carrier destination: the BSSID with the locally administered (U/L) bit set. Any individual MSDU destination address receives unicast treatment on the air, because the 802.11 receiver address of every uplink frame is the BSSID in any case. However, split AP architectures (a host processor plus a radio coprocessor) commonly consume an MSDU addressed to the AP's own MAC address inside the radio and never deliver it to the bridge host, so the plain BSSID shall not be used. Setting the U/L bit yields a deterministic, locally administered unicast carrier address that needs no discovery and collides with no real device. The bridge shall restore the talker's advertised destination address on wired egress, keyed by `stream_id`, so the carrier value is otherwise opaque. The bridge shall not forward a frame addressed to the carrier with that destination unchanged: it restores the frame, handles it itself, or discards it.

   A bridge that switches the wireless port in software, such as a Linux bridge, would otherwise flood carrier frames as unknown unicast (informative).

   Setting the bit leaves a BSSID that is already locally administered unchanged, and a second BSS on one radio often has such a BSSID. An access point whose BSS carries streams shall therefore either use a universally administered BSSID for that BSS, or treat stream frames addressed to that BSSID as carrier frames. In the second case, the carrier shares its destination with the access point's own traffic, such as gPTP and ATDECC, so the access point shall identify stream frames by their `stream_id` and the station that advertised the stream, not by their destination.
3. If the listener is another station in the same BSS, the talker shall send a unicast copy to each listener, addressed as in AVB Lite unicast transport; the AP relays individually addressed frames without the group addressed penalty.
4. Group addressed stream transmission by a station is permitted only as a last-resort compatibility fallback and should be expected to carry no more than a few hundred packets per second.

**Caution (informative).** Because the access point receives a station talker's frames, the Block Ack window it grants and the receive buffers it keeps for those frames limit the station's frame rate. One access point tested with this profile, built from a host processor and a radio coprocessor, configured the coprocessor with its platform's default Wi-Fi configuration: a receive Block Ack window of 6 frames, with 10 static and 32 dynamic receive buffers. It granted 6-frame windows on every TID, and a station talker sending 4000 frames a second lost 3% of them to full transmit queues; with a 32-frame window, it lost 0.26%. Access points are best configured with a Block Ack window and receive buffers sized for stream traffic, and tested with a station talker at the frame rates they admit.

### 3.4 Listener Behavior

A wireless listener shall accept stream frames whose destination address is either its own MAC address or the advertised destination address, and shall match streams by `stream_id`, as an AVB Lite listener does.

### 3.5 Control Traffic

The re-addressing above applies to stream data frames. ATDECC's ADP and AECP frames shall cross the wireless hop unchanged, as they cross any bridge: ADP frames, group addressed to `91:E0:F0:01:00:00`, stay group addressed, and AECP frames stay individually addressed. Their rate, a few frames a second for each entity, is well within the rate at which 802.11 delivers group addressed frames, and an advertisement lost on the air is repeated within seconds. gPTP over the hop is as specified in §2, and the access point takes part in MRP on its wireless port as a bridge does on any port.

ACMP frames are also group addressed, and a group addressed frame sent toward a station is neither acknowledged nor retried (§3). A controller tries an ACMP command only twice, so over a busy hop a connect or disconnect can fail outright. The access point shall therefore also send each ACMP frame that it forwards toward its wireless port as an individually addressed copy to the station that runs the entity the frame is for:

- for a CONNECT_TX, DISCONNECT_TX, GET_TX_STATE or GET_TX_CONNECTION command, the talker;
- for a CONNECT_RX, DISCONNECT_RX or GET_RX_STATE command, the listener;
- for a CONNECT_TX or DISCONNECT_TX response, the listener, and for any other response, the controller.

The access point learns which station runs an entity from the source address of that entity's ADP advertisements on the wireless port. The group addressed frame shall be sent as well, for stations that monitor ACMP. A station shall accept ACMP frames addressed to its own address as well as those addressed to `91:E0:F0:01:00:00`. If it receives the same command twice, as identified by its controller and `sequence_id`, it shall answer only once. ACMP frames that a station sends go to the access point individually addressed on the air, and are acknowledged and retried, as all of a station's frames are.

### 3.6 Stream Class

Class B is the hop's primary class (§4), so a station listener requests it: the listener shall set CLASS_B (IEEE 1722.1-2021 Table 8-4) in each CONNECT_TX command it sends.

A talker that keeps ACMP connection state, as IEEE 1722.1 Clause 8 specifies, shall send each stream in one class at a time, and its listeners determine that class:

1. If no other listener is connected, a CONNECT_TX command shall set the stream's class: Class B if CLASS_B is set, and Class A if it is clear. An earlier connection of the requesting listener itself does not count as another listener.
2. While another listener is connected, a command requesting the other class shall leave the stream's class unchanged: the talker shall answer SUCCESS and indicate the stream's current class in the response's CLASS_B flag, and the listener shall reserve the stream in that class.
3. A talker shall not refuse a command because of the class it requests.

Some talkers keep no listener state and do not use CLASS_B. Such a talker sends its streams in Class A, so they reach stations only under the conditions in which §4 admits Class A.

A talker that does not use CLASS_B ignores the flag, so a listener that sets it changes nothing for that talker.

### 3.7 Encapsulation on the Air

On the wireless hop, each stream data frame shall be carried as one MSDU, in the same way that IEEE 802.11 carries any Ethernet frame, with the destination address that §3.2 and §3.3 give it. Every station and access point shall accept stream frames carried this way. IEEE 802.11's own aggregation mechanisms, A-MSDU and A-MPDU, may combine them for transmission. A device shall use any other encapsulation, such as several AVTPDUs in one MSDU, only toward a peer that has indicated support for it by means outside this profile. Such encapsulations are not part of this profile, and other implementations need not understand them.

### 3.8 User Priority on the Air

IEEE 802.11 maps a frame's user priority (UP), which is its PCP, to an access category (IEEE 802.11-2020 Table 10-1). At the default SR class priorities (IEEE 802.1Q Table 6-5), Class A frames would be sent as AC_BE and Class B frames as AC_BK, the categories with the least favorable access to the medium. The access point should transmit stream data frames toward stations at UP 5 (AC_VI), whatever their PCP.

The UP applies only on the wireless hop. A station shall transmit its stream frames at the UP given by their PCP. On wired egress, the access point shall give stream frames the PCP of their SR class, whatever UP they crossed the air at, looked up by `stream_id` as when it restores their destination address (§3.3). It shall never give them a PCP derived from the UP. A stream frame leaving the hop with another PCP would no longer be SR class traffic to the wired bridges, which would either queue it without the shaper or remap it at an SRP domain boundary.

**Note (informative).** If stations also sent their own stream frames at AC_VI, they would contend with the access point's downlink in the same category. When this was tested, the station's downlink delivery fell by more than its uplink delivery gained.

---

## 4. Admission

The access point shall admit streams toward its wireless port by SRP, as a bridge does, with two additions that reflect the costs of 802.11: it counts frames as well as bytes, and it counts each listener station's own copy of a stream (§3.2), whereas a wired port carries one copy for all the listeners behind it.

1. **Frames.** A stream's frame rate, in frames a second, is the MaxIntervalFrames of its TSpec multiplied by the number of intervals a second of its class: 8000 for Class A and 4000 for Class B. The access point shall serve a listener station only while the total frame rate of all the streams it sends on the wireless port, counting each listener station's copy, stays within its frame budget. The frame budget is 75% of the individually addressed frames a second that the access point can deliver in its BSS, as measured by the access point or configured on it; the rest is left to best-effort traffic, just as SRP leaves a quarter of a link's bandwidth. The deliverable rate shall be counted in the same unit as the streams' frames, namely stream frames delivered to stations, whatever aggregation of them the access point uses (§3.7).
2. **Copies.** SRP's bandwidth admission on the wireless port shall count each listener station's copy.

If a stream's first listener station would not fit, the access point shall declare Talker Failed with `insufficient_bandwidth` toward the wireless port. A further listener station that would not fit shall not be served, like a listener beyond the fan-out limit (§3.2), and is counted in `listeners_unserved`. In the listener declaration that it passes upstream, the access point shall count a listener station that it does not serve as AskingFailed, whatever the station declares, and it shall send that station no stream frames. Implementations should log the basis for admission and every rejection, so that a failure relayed from upstream can be distinguished from a local decision.

**Class A.** The access point shall admit Class A toward its wireless port, subject to the same checks, only if it delivers at least 12000 individually addressed frames a second, and only while CLASS_A_ALLOWED is set (§5.2); otherwise, it shall declare Talker Failed with `insufficient_bandwidth_for_traffic_class`. A rate of 12000 frames a second gives a frame budget of 9000, which holds one Class A stream with a quarter of the rate left to best-effort traffic. CLASS_A_ALLOWED shall be clear by default, because IEEE 802.1BA excludes Class A over 802.11 and the hop's latency varies with contention and retransmission.

**MRP on the wireless port.** Every MRPDU costs airtime, and the access point sends each station its own copy. On its wireless port, the access point may therefore set its `leavealltimer` to a value between 30 s and 60 s, where the AVB Core Profile gives 10 s to 15 s for other ports (AVB Core Profile, §3.1), and it need not send LeaveAll while no station is associated. The other MRP timers are as the AVB Core Profile specifies.

As any bridge does, the access point adds the portTcMaxLatency of its wireless port to the Accumulated Latency of a Talker Advertise (IEEE 802.1Q 35.2.2.8.6). On that port, portTcMaxLatency shall include the hop's queuing, contention for the medium and retransmissions, as measured by the access point or configured on it, for each class that it admits.

A Class A stream across the hop plays out on time only if its talker's max transit time covers the latency that the stream accumulates, including the hop's latency, so controllers raise the max transit time to that value, where the talker allows it (informative).

Over 802.11, every frame costs airtime, whatever its size, to contend for the medium and to be acknowledged, so a stream's frame rate matters more than its byte count. Formats sized for Class B send one frame per Class B interval, 4000 frames a second: AAF with 12 samples per frame at 48 kHz, 24 at 96 kHz, and 48 at 192 kHz, provided that each frame fits in one Ethernet frame (at 192 kHz, up to 7 channels of 32-bit samples). Stations and talkers that serve a wireless hop shall offer these formats, with 2 channels as well as with their full channel count, in addition to any other formats, and talkers sending toward a wireless hop should use them. A stereo stream uses a quarter of the bytes of an 8-channel stream at the same frame rate, which leaves room on a busy hop. Formats sized for Class A send one frame per Class A interval, 8000 frames a second, with 6 samples per frame at 48 kHz. Carried in Class B, as two frames per interval, they use twice as many frames on the hop as formats sized for Class B.

The deliverable unicast rate limits the practical number of streams. An access point that delivers roughly 8000 individually addressed frames a second has a frame budget of 6000. That budget holds one Class B stream of 4000 frames a second, or its fan-out equivalent, but is too small for any Class A stream, and the fan-out limit of §3.2 should be set accordingly.

**Caution (informative).** A format sized for Class A that is carried in Class B has a MaxIntervalFrames of 2, a value that many networks never carry, because they send such formats in Class A at one frame per interval. IEEE 802.1Q clause 34 counts each frame's overhead (header and tag, FCS, preamble and inter-frame gap) once per frame, that is, MaxIntervalFrames times per interval. One wired bridge tested with this profile counted the overhead once per interval instead, reserved too little bandwidth, and passed 7380 of such a stream's 8000 frames a second, while passing every frame of a 12-sample stream. Admission and shaping, including the access point's, are best tested at a MaxIntervalFrames above 1 as well as at 1. Talkers that use formats sized for Class B avoid this case.

---

## 5. Discovery and Status

A controller learns that an interface is wireless, which access point a station is associated with, and the state of the hop's link and time synchronization through the AVB Wireless status query. The query is an IEEE 1722.1 AECP `VENDOR_UNIQUE_COMMAND` / `VENDOR_UNIQUE_RESPONSE` exchange under the MA-S of the AVB Lite profile, with sub-protocol identifier `0x005`, encoded as `8C 1F 64 36 C0 05`. Stations shall answer it, and so shall access points that run an ATDECC entity, for their wireless port. The query does not repeat what IEEE 1722.1 GET_AVB_INFO already reports: the grandmaster, the link's propagation delay and asCapable.

This is a first version of the query: it is enough to place each station under its access point and to monitor the hop, but not to manage the Wi-Fi network.

### 5.1 GET_WIRELESS_STATUS

The command and the response both begin with the following fields after `protocol_id`:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 0 | 2 | `u` (bit 15), `command_type` (bits 14 to 0) | `u` is 1 in an unsolicited response; `command_type` is `0x0000`, GET_WIRELESS_STATUS (`0x0001` is SET_WIRELESS_CONFIG, §5.2) |
| 2 | 2 | `avb_interface_index` | The AVB_INTERFACE descriptor to which the status applies |

The command carries no further fields. The response continues with the following fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 4 | 1 | `flags` | Bit 0 ACCESS_POINT: set if the interface is an access point's wireless port, clear if it is a station's. Bit 1 LOCKED: a station's time is locked (§2.6). Bit 2 HOLDOVER: a station is holding over (§2.6). Bit 3 SERVO_ERROR_VALID. Bit 4 RTT_VALID. Bit 5 CLASS_A_ALLOWED (§5.2). Other bits shall be zero. |
| 5 | 1 | `time_mode` | 0 for none, 1 for Mode A over FTM, 2 for Mode A over TM (§2.3), 3 for Mode B, beacon carrier (§2.4) |
| 6 | 1 | `band` | 0 for not known, 1 for 2.4 GHz, 2 for 5 GHz, 3 for 6 GHz |
| 7 | 1 | `channel` | The primary channel number, 0 when not known |
| 8 | 2 | `channel_width` | In MHz, 0 when not known |
| 10 | 1 | `phy_generation` | The Wi-Fi generation of the negotiated PHY: 3 for 802.11a, b or g, 4 for 802.11n, 5 for 802.11ac, 6 for 802.11ax, 7 for 802.11be; 0 when not known |
| 11 | 1 | `rssi` | On a station, its RSSI from its access point in dBm, signed; `0x7F` on an access point, whose per-station RSSI values are in the station list, or when not known |
| 12 | 2 | `phy_rate` | On a station, its current transmit PHY rate in Mb/s, 0 when not known |
| 14 | 1 | `ftm_success` | On a station, the percentage of FTM measurements that were valid over the last 10 s; `0xFF` without FTM, and on an access point |
| 15 | 1 | `as_capable_reason` | The reason asCapable is FALSE on a Mode A station: 1 for a granted number of FTM frames per burst other than three or two (IEEE 802.1AS-2020 §12.4), 2 for neither FTM nor TM with the other end, 3 for no gPTP-capable Signaling from the other end. It is 0 when asCapable is TRUE, in Mode B (whose port is not an IEEE 802.1AS port), and on an access point (where asCapable is per station) |
| 16 | 1 | `ftm_burst_frames` | On a station, the number of frames per burst granted; 0 without FTM; `0xFF` when not known, for example when the platform does not report the grant, and on an access point |
| 17 | 1 | `listeners_unserved` | On an access point, the number of listeners declaring Ready on its wireless port that it does not serve, beyond its fan-out limit (§3.2); 0 on a station, `0xFF` when not known |
| 18 | 1 | `ftm_burst_duration` | On a station, the granted Burst Duration, encoded as in IEEE 802.11 (2 for 250 µs up to 11 for 128 ms, 15 for no preference); 0 without FTM; `0xFF` when not known, and on an access point |
| 19 | 1 | `ftm_min_delta` | On a station, the granted Min Delta FTM in units of 100 µs, encoded as in IEEE 802.11; 0 without FTM; `0xFF` when not known, and on an access point |
| 20 | 4 | `ftm_rtt` | The last valid FTM round trip in nanoseconds, signed; valid when RTT_VALID is set |
| 24 | 4 | `servo_error` | On a station, the servo's error estimate in nanoseconds, signed; valid when SERVO_ERROR_VALID is set. It is not an absolute measurement against the grandmaster |
| 28 | 4 | `association_age` | Seconds since a station associated, or since an access point started its BSS |
| 32 | 2 | `time_age` | Milliseconds since a station last applied a time element, from a beacon or FTM; `0xFFFF` if it has applied none or the time is beyond the range |
| 34 | 2 | `ap_resets` | The number of access point resets that a station has seen (§2.6) since it started |
| 36 | 6 | `bssid` | On a station, the BSSID of its access point; on an access point, its own BSSID |
| 42 | 10 | `ap_port_identity` | The gPTP port identity of the access point's wireless port: on a station, that of the port it follows; on an access point, its own |
| 52 | 4 | `downlink_readdressed` | On an access point, the number of stream frames re-addressed to a station (§3.2) since it started; 0 on a station |
| 56 | 4 | `downlink_unmapped` | On an access point, the number of group addressed stream frames with no listener mapping (§3.2) |
| 60 | 4 | `downlink_dropped` | On an access point, the number of stream frames dropped because of back-pressure on the wireless port |
| 64 | 4 | `uplink_restored` | On an access point, the number of stream frames from stations whose advertised destination address it restored (§3.3) |
| 68 | 4 | `frame_budget` | On an access point, its frame budget for its wireless port (§4), which is 75% of the frames a second it can deliver; 0 on a station |
| 72 | 4 | `frames_committed` | On an access point, the total frames a second of the streams it sends on its wireless port, counting each listener station's copy (§4); 0 on a station |
| 76 | 2 | `station_count` | On an access point, the number of station entries that follow; 0 on a station |
| 78 | 8 × n | `stations` | One entry per associated station: its MAC address (6 bytes), its RSSI in dBm, signed (1 byte, `0x7F` when not known), and flags (1 byte: bit 0 FTM_INITIATOR; bit 1 FTM_KNOWN, set if the access point knows the station's FTM capability). As many entries as fit in the response are included, and the rest are left out |

On an access point, the fields that only a station has (its RTT, servo error and FTM values) shall be reported as unknown: RTT_VALID and SERVO_ERROR_VALID are clear, and the FTM fields are set as described above. An access point may answer with a station list from a cache refreshed outside the command's processing path, for example when reading the list requires a call to a separate radio chip. With `bssid` and `ap_port_identity`, a controller places a station under its access point; GET_AS_PATH names the bridge's clock but not its BSSID. Counters wrap. The response's `status` shall be SUCCESS; NO_SUCH_DESCRIPTOR for an `avb_interface_index` that the entity does not have; NOT_SUPPORTED for an interface that is not wireless; or NOT_IMPLEMENTED from an entity without AVB Wireless support.

Whenever `flags`, `time_mode`, `band`, `channel`, `channel_width`, `phy_generation`, `as_capable_reason`, the granted burst parameters, `listeners_unserved`, `frame_budget`, `frames_committed`, `bssid`, `ap_port_identity` or `station_count` changes, an entity shall send the response unsolicited, with `u` set, to each controller registered for unsolicited notifications. The measurements and counters change too often to be reported this way; controllers poll them instead, at most once every 5 s.

### 5.2 SET_WIRELESS_CONFIG

An access point shall implement SET_WIRELESS_CONFIG. A station may implement it; a station that does not shall answer NOT_IMPLEMENTED.

After `avb_interface_index`, the command and the response both carry the following fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 4 | 1 | `config_flags` | Bit 0 CLASS_A_ALLOWED: when set, an access point admits Class A toward its wireless port (§4). It is clear by default. A controller may set it on an access point that delivers at least 12000 frames a second (§4), and may clear it to keep Class A off the hop again. Other bits shall be zero. |
| 5 | 3 | reserved | 0 |

The response shall carry the interface's configuration after the command has been applied. Its `status` shall be SUCCESS; NO_SUCH_DESCRIPTOR; BAD_ARGUMENTS for a set reserved bit, or for CLASS_A_ALLOWED set on a station or on an access point that delivers fewer than 12000 frames a second; ENTITY_LOCKED when another controller has locked the entity; ENTITY_ACQUIRED when another controller has acquired the entity of an access point (the entity of a station cannot be acquired: AVB Core Profile, §5.2); NOT_SUPPORTED for an interface that is not wireless; or NOT_IMPLEMENTED. CLASS_A_ALLOWED shall not persist across restarts, so Class A is off again after a restart. A change applies to streams already declared as well as to new ones: the access point shall run admission again for the declared streams, so a Talker Failed that it declared for Class A clears without waiting for the talker to declare again. A change is reported with an unsolicited GET_WIRELESS_STATUS response.

---

## 6. Conformance

In the Status column, M is mandatory, R is recommended and O is optional.

| ID | Requirement | Status | Reference |
|----|-------------|--------|-----------|
| WL-01 | Station recovers time in Mode A or Mode B, never by converting FTM `t1` through the beacon's TSF mapping | M | §2.1 |
| WL-02 | AP sends individually addressed Announce and gPTP-capable Signaling to each station | M | §2.2 |
| WL-03 | Mode A: IEEE 802.1AS-2020 §12.7 element in FTM or TM frames, the frames' timestamp counter mapped to gPTP time in hardware, FTM `t1` and `t4` compared modulo 2^48 | M | §2.3 |
| WL-04 | Mode A over FTM: station requests the log -5 burst parameters, those of IEEE 802.1AS-2020 §12.6, or interim ones with asCapable FALSE and the grant reported | M | §2.3 |
| WL-05 | Mode A over FTM: station re-phases its schedule at random after a refused, failed or late session, once any wait has passed | R | §2.3 |
| WL-06 | Mode B: AP publishes the beacon time element with both values sampled together, refreshes it without blocking wired gPTP, and keeps the TLV's grandmaster fields current | M | §2.4.1 |
| WL-07 | Mode B: FTM used for link delay only; invalid measurements never used as samples | M | §2.4.2 |
| WL-08 | Mode B: station reports asCapable FALSE for its Wi-Fi port | M | §2.4 |
| WL-09 | Mode B: station deduplicates elements and tracks the upper envelope of the offset | M | §2.4.3 |
| WL-10 | AP runs an FTM responder, sets the FTM Responder Extended Capability, and keeps a fixed channel width | M | §2.5 |
| WL-11 | Station stays in active mode, treats a new BSSID or a TSF going backward as a new time source, and presents no media until locked | M | §2.6 |
| WL-12 | Stream frames individually addressed on the WLAN | M | §3.1 |
| WL-13 | Bridge translates downlink streams to listener MAC addresses using SRP state | M | §3.2 |
| WL-14 | Bridge never switches to group addressing on the wireless port | M | §3.2 |
| WL-15 | Wireless talker advertises a MAAP DA and transmits to the BSSID carrier with the U/L bit set | M | §3.3 |
| WL-16 | AP uses a universally administered BSSID for each BSS that carries streams, or treats stream frames addressed to that BSSID as carrier frames | M | §3.3 |
| WL-17 | Bridge never forwards a frame addressed to the carrier with that destination unchanged | M | §3.3 |
| WL-18 | Listener accepts its own MAC address or the advertised DA as destination, and matches streams by stream_id | M | §3.4 |
| WL-19 | AP forwards ADP and AECP unchanged in both directions | M | §3.5 |
| WL-20 | AP uses a `leavealltimer` of 30 s to 60 s on its wireless port, and sends no LeaveAll while no station is associated | O | §4 |
| WL-21 | AP also sends each ACMP frame, individually addressed, to the station running the entity that the frame is for | M | §3.5 |
| WL-22 | Station accepts ACMP addressed to its own address, and answers a repeated command only once | M | §3.5 |
| WL-23 | Station listener sets CLASS_B in its CONNECT_TX commands | M | §3.6 |
| WL-24 | Talker keeping ACMP state takes a stream's class from its listeners, answers a request for the other class with the current class, and never refuses a command because of its class | M | §3.6 |
| WL-25 | One stream frame per MSDU on the air, combined only by A-MSDU or A-MPDU; other encapsulations used only toward a peer that has indicated support | M | §3.7 |
| WL-26 | AP transmits stream frames toward stations at UP 5 | R | §3.8 |
| WL-27 | Station transmits its stream frames at the UP given by their PCP | M | §3.8 |
| WL-28 | AP gives stream frames the PCP of their SR class on wired egress, never one derived from the UP used on the air | M | §3.8 |
| WL-29 | AP admits streams by checking their TSpecs against its frame budget and SRP's bandwidth, counting each listener station's copy and counting the deliverable rate in stream frames | M | §4 |
| WL-30 | AP counts a listener station that it does not serve as AskingFailed in the declaration it passes upstream, and sends that station no stream frames | M | §4 |
| WL-31 | AP admits Class A only if it delivers at least 12000 frames a second and only while CLASS_A_ALLOWED is set; the flag is clear by default | M | §4 |
| WL-32 | AP's portTcMaxLatency on its wireless port includes the hop's queuing, contention and retransmissions | M | §4 |
| WL-33 | Stations and talkers serving a wireless hop offer AAF at one frame per Class B interval, with 2 channels and with their full channel count | M | §4 |
| WL-34 | Stations, and APs running an ATDECC entity, answer GET_WIRELESS_STATUS and send the response unsolicited on change | M | §5.1 |
| WL-35 | Mode B: AP applies a station's message interval request only to what it sends to that station; a station that has asked the AP to stop ignores the beacon element | M | §2.2 |
| WL-36 | Mode A over FTM: station starts its first session at a random point in the sync interval | R | §2.3 |
| WL-37 | Mode A over FTM: AP grants both the burst parameters of IEEE 802.1AS-2020 §12.6 and those for log -5 | M | §2.5 |
| WL-38 | Mode B: AP samples the gPTP time before the TSF, so that any residual gap is one-sided | R | §2.4.1 |
| WL-39 | Mode B: station matches the beacon time element on OUI `8C:1F:64`, type `0x36` and the leading data `C0 06` | M | §2.4.1 |
| WL-40 | Mode B: station filters the FTM round trip on its signed value being positive, and keeps the last good link delay when a measurement fails | M | §2.4.2 |
| WL-41 | Mode B: on a change of `gmTimeBaseIndicator`, station applies a known, small `lastGmPhaseChange` to its offset, and acquires again only on a large or unknown step | M | §2.4.3 |
| WL-42 | Station gates its media again on loss of lock | M | §2.6 |
| WL-43 | Station treats the beacon time element as optional | M | §2.7 |
| WL-44 | AP counts the listeners that it does not serve in `listeners_unserved` | R | §3.2 |
| WL-45 | Bridge restores the advertised destination address of a station talker's stream frames on wired egress, looked up by stream_id | M | §3.3 |
| WL-46 | If it treats stream frames addressed to its BSSID as carrier frames, AP identifies them by their stream_id and the station that advertised the stream, not by their destination | M | §3.3 |
| WL-47 | If a listener is another station in the same BSS, wireless talker sends a unicast copy to each such listener, addressed as in AVB Lite unicast transport | M | §3.3 |
| WL-48 | Listener reserves the stream in the class that the CLASS_B flag of the CONNECT_TX response indicates | M | §3.6 |
| WL-49 | AP declares Talker Failed toward its wireless port with `insufficient_bandwidth` if a stream's first listener station does not fit, and with `insufficient_bandwidth_for_traffic_class` if it does not admit Class A | M | §4 |
| WL-50 | Answers GET_WIRELESS_STATUS with SUCCESS, with NO_SUCH_DESCRIPTOR for an interface index it does not have, or with NOT_SUPPORTED for an interface that is not wireless | M | §5.1 |
| WL-51 | Reports each GET_WIRELESS_STATUS field that does not apply to its role, or whose value it does not know, with the value given for that case | M | §5.1 |
| WL-52 | Sets the unassigned bits of `flags` and `config_flags`, and the reserved field of SET_WIRELESS_CONFIG, to zero | M | §5.1, §5.2 |
| WL-53 | Answers SET_WIRELESS_CONFIG with the interface's configuration after the command has been applied; with BAD_ARGUMENTS for a set reserved bit, or for CLASS_A_ALLOWED set on a station or on an AP that delivers fewer than 12000 frames a second; and with ENTITY_LOCKED when another controller has locked the entity, or ENTITY_ACQUIRED when another controller has acquired the entity of an AP | M | §5.2 |
| WL-54 | AP applies a change of CLASS_A_ALLOWED to streams already declared by running admission again, and does not keep the flag across restarts | M | §5.2 |
| WL-55 | AP implements SET_WIRELESS_CONFIG; a station that does not implement it answers NOT_IMPLEMENTED | M | §5.2 |
| WL-56 | Mode A over FTM: station requests the log -5 burst parameters | R | §2.3 |
