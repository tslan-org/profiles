# AVB Lite Profile

A profile that gives AVB endpoints a working, if degraded, path over Ethernet switches that are not AVB bridges, including unmanaged consumer switches, using only Layer 2 mechanisms.

Version: 1.0-draft

---

## 1. Scope

AVB Lite gives AVB endpoints a working, if degraded, path on networks that have no AVB bridges. It keeps the AVB endpoint stack (AVTP streams, stream IDs, presentation time, ATDECC and MSRP declarations) and, over switches that take no part in AVB, comes as close to AVB behavior and performance as Layer 2 mechanisms allow. AVB itself remains the way to obtain AVB's guaranteed performance; AVB Lite is the path an AVB endpoint takes when it finds no AVB bridge (§2).

An endpoint that supports AVB Lite is an AVB endpoint, and shall meet the AVB Core Profile. While it operates in AVB Lite, the AVB Lite PTP profile (§5) takes the place of the AVB Core Profile's time synchronization, and CVU SRP (§6) takes the place of its stream reservation.

When the switches do none of the work of an AVB bridge, the endpoints take on as much of that work as they can, and the rest is lost:

- **Time:** an IEEE 1588 profile runs end to end, with hardware timestamps at the endpoints only. Unlike an 802.1AS bridge, no switch measures its own delay, so synchronization is looser and depends on load (§5).
- **Reservation:** MSRP declarations are exchanged between endpoints, and each endpoint admits streams against its own link (§6). Links between switches are not checked.
- **Shaping:** talkers pace their streams, and 802.1p priority applies on switches that support it (§7). Without the credit-based shapers of AVB bridges, latency stays bounded only while priority is in effect or best-effort traffic stays light.

AVB Lite runs on two kinds of network (§7):

- **Baseline:** any Ethernet switch in its default configuration, including unmanaged consumer switches. Streams are admitted, confined and synchronized as on an enhanced network, and latency stays within the §7 targets while best-effort traffic on media ports stays light.
- **Enhanced:** managed switches configured as §7 describes, which keep latency within the targets under load.

Endpoints and switches may link at any speed of 100 Mb/s or more, and the links in one network may run at different speeds (§5 corrects for the difference). Only Layer 2 mechanisms are used: no IP, IGMP or switch management protocol is required.

An AVB Lite system is a single L2 domain. Its size is limited by bandwidth and by the PTP message load, not by a fixed number of endpoints or streams:

- **Unicast streams** use only the links on their path. Each endpoint admits the streams that cross its own link (§6). An eight-channel 48 kHz AAF stream uses about 17 Mb/s on the wire, so a 100 Mb/s endpoint can send or receive about four such streams, and a 1 Gb/s endpoint about 45. Links between switches carry every stream that crosses them, and no endpoint checks them; the operator keeps the media they carry within 75% of their bandwidth.
- **Escalated multicast streams** (§6) are flooded by non-AVB switches to every port in the domain, so together they must fit within 75% of the bandwidth of the slowest port in the domain, even if the endpoint on that port does not listen to them. If a 100 Mb/s device is present, that is about four eight-channel streams. No admission rule checks this, so escalation is off unless an operator allows it where the media VLAN is confined (§6).
- **PTP** load at the grandmaster grows with the number of endpoints, because the grandmaster timestamps and answers one `Delay_Req` per follower per second. With unicast delay requests (§5), every other endpoint receives only the grandmaster's 17 Sync, Follow_Up and Announce messages per second (two-step). If followers send their delay requests multicast, every endpoint also receives each follower's `Delay_Req` and the matching `Delay_Resp`: two more messages per second for each follower. A grandmaster-capable endpoint should state how many followers it can serve, and the smallest such figure among the endpoints that may become grandmaster limits the size of the domain.

---

## 2. Automatic AVB Lite Fallback

An AVB endpoint that also supports AVB Lite shall automatically fall back to AVB Lite when it detects that it is not connected through an AVB-capable bridge.

### 2.1 Endpoint Declaration TLV

So that peer endpoints can detect each other across a non-AVB bridge that floods the bridge-group multicast address (`01:80:C2:00:00:0E`), every AVB Lite-capable endpoint shall append an organization extension TLV (IEEE 1588-2019, 14.3) with the following content to every `Pdelay_Req`, `Pdelay_Resp`, and `Pdelay_Resp_Follow_Up` it transmits:

| Field | Width | Value |
|-------|-------|-------|
| `tlvType` | 2 bytes | `0x8000` (ORGANIZATION_EXTENSION_DO_NOT_PROPAGATE, IEEE 1588-2019, 14.3.2.1) |
| `lengthField` | 2 bytes | `0x0008` (length of `organizationId` + `organizationSubType` + `dataField` + `pad` = 3 + 3 + 1 + 1) |
| `organizationId` | 3 bytes | `8C:1F:64` (the 24-bit MA-L prefix of the MA-S OUI `0x8C1F6436C`) |
| `organizationSubType` | 3 bytes | `36:C0:01` (top 12 bits = MA-S suffix `0x36C`, bottom 12 bits = AVB Lite TLV sub-id `0x001` for Endpoint Declaration) |
| `dataField` | 1 byte | `0x01` : the sender is an endpoint, not a bridge |
| `pad` | 1 byte | `0x00`, ignored by receivers |

IEEE 1588 requires the `lengthField` of every TLV to be even, and implementations enforce this: linuxptp's ptp4l, for example, discards an entire message that carries a TLV with an odd `lengthField`. The `pad` octet makes the TLV length even. IEEE 1588-2019 retains the ORGANIZATION_EXTENSION type `0x0003` only for extensions that predate it, and requires new extensions to use `0x4000` or `0x8000` (IEEE 1588-2019, 14.3.2.1), as IEEE 802.1AS-2020 does for its own new TLVs. The TLV is of the do-not-propagate type because it describes the link on which it is sent.

Earlier revisions of this profile specified a `tlvType` of `0x0003` and a `lengthField` of `0x0007`, with no `pad`. Receivers shall recognize the TLV with a `tlvType` of either `0x8000` or `0x0003` and a `lengthField` of 7 or more, reading `dataField` at the same offset in each case, so that endpoints of all revisions recognize each other.

The TLV is needed in gPTP-mode Pdelay messages, not only in the §2.3 beacon. When two AVB Lite endpoints are connected through a switch that floods `01:80:C2:00:00:0E`, each sees exactly one Pdelay responder (the other endpoint), so neither condition 2 nor condition 3 of §2.2 fires. The TLV is then the only indication that no AVB bridge lies between them.

A compliant 802.1AS bridge terminates the Pdelay protocol at its boundary clock and re-originates `Pdelay_Req`, `Pdelay_Resp`, and `Pdelay_Resp_Follow_Up` from its own port without copying TLVs that endpoints originated, so the Endpoint Declaration TLV does not pass through an AVB-aware bridge. Under IEEE 1588-2019, 14.1 and 14.3.2.3, a recipient that does not recognize a TLV ignores it, which preserves backward compatibility with bridges and endpoints that are not AVB Lite-aware.

### 2.2 Fallback Conditions

An endpoint shall arm fallback detection on every Ethernet link-up event. Three conditions shall be evaluated in parallel and continuously for the lifetime of the link. The first condition to fire triggers fallback to AVB Lite:

1. **Endpoint TLV detected.** A `Pdelay_Req`, `Pdelay_Resp`, or `Pdelay_Resp_Follow_Up` arrives carrying the Endpoint Declaration TLV defined in §2.1. This indicates that the sender of the message is also an endpoint, and therefore that no AVB-aware bridge sits between the two devices.
2. **Nine consecutive `Pdelay_Req` attempts unanswered.** This mirrors the 802.1AS-2020 §11.5.3 `allowedLostResponses` default of 9: the same counter that sets `asCapable` to false at the gPTP layer also triggers fallback at the profile layer. The counter is reset to zero whenever a `Pdelay_Resp` is received. This condition indicates either an isolated link or a network with no compliant peer. (Earlier revisions of this profile used 3, the 802.1AS-2011 value. Field experience showed that a transient ingress loss of about 3 s on a healthy AVB link could trip the fallback latch, which §2.2.1 then makes permanent until a link-flap.)
3. **Two or more distinct responders to a single `Pdelay_Req`.** If, in any single Pdelay cycle, responses arrive from two or more distinct `sourcePortIdentity` values, fallback fires. A compliant AVB bridge presents exactly one boundary-clock peer per port, so more than one responder to a single request indicates a non-compliant Layer 2 network, such as a switch that floods the bridge-group multicast address `01:80:C2:00:00:0E`.

A switch that filters `01:80:C2:00:00:0E`, as IEEE 802.1Q bridges and many managed switches do, delivers no Pdelay responses at all. Condition 2 then fires about 9 s after link-up, and neither the TLV nor the §2.3 beacon crosses that switch.

Conditions 2 and 3 are evaluated in the same way whether the link has just come up or has been operating for hours. A peer or bridge that drops out, or a topology change that introduces a flooding bridge, triggers fallback just as it would have at startup. This matches the continuous evaluation of 802.1AS.

If none of the three conditions fires (that is, exactly one peer responds with valid `Pdelay_Resp` messages and that peer does not advertise itself as an endpoint), the endpoint remains in standard AVB / gPTP operation and treats that single responder as an AVB-aware bridge. Condition 1 still fires on any endpoint TLV that arrives later, for example from a peer that boots and begins sending §2.3 beacons, and moves the endpoint into AVB Lite without requiring a link-flap.

Once made, the decision to fall back shall be latched until the next Ethernet link-up event, which is the canonical re-arming point. The per-port `asCapable` flag of 802.1AS can become true again automatically when Pdelay exchanges start succeeding again, but the fallback is not reversed when Pdelay responses return; §2.2.1 explains why.

#### 2.2.1 Promotion back to standard AVB is not permitted

Once an endpoint has fallen back to AVB Lite, it shall not promote itself back to standard AVB / gPTP operation while the link remains up, regardless of what the network later appears to show.

An endpoint has no reliable way to distinguish an AVB-aware bridge that has started answering its `Pdelay_Req` from a non-AVB switch that is forwarding the Pdelay messages of another gPTP device. If a switch floods `01:80:C2:00:00:0E` and delivers the `Pdelay_Resp` of a single gPTP device that does not send the §2.1 Endpoint Declaration TLV, that response looks exactly like a response from a bridge: one responder, valid messages and no TLV. An endpoint that has fallen back already has evidence from §2.2 that its path is not AVB-aware. Promoting itself on such a response would therefore often be a false positive, and would put the endpoint back into gPTP and MSRP on a path with no AVB-aware bridge.

The drawback is that an endpoint that fell back because an AVB-aware bridge answered late, such as a bridge whose gPTP starts after its ports come up, stays in AVB Lite until promotion is initiated externally.

If the operator or controller knows that the topology has changed and the network is now genuinely AVB-aware, promotion shall be initiated by an external action: either an Ethernet link-flap that re-arms the §2.2 evaluator, or a reconfiguration command from a controller that restarts the PTP daemon. Implementations may expose a vendor-specific control to trigger such a restart, but the criteria for using it are out of scope for this profile.

A future revision of this profile may permit promotion if it defines a reliable way for an endpoint to identify an AVB-aware bridge.

When it falls back, the device shall report its active operating mode to the controller through the status query defined in [§2.4](#24-mode-reporting), and shall not use MSRP reservations for AVB Lite streams. AVB Lite streams shall follow the timing, QoS, admission-control, and conformance requirements defined by this profile.

A device should prefer standard IEEE 802.1BA operation when none of the §2.2 conditions is met, unless the operator or controller configures it otherwise.

### 2.3 Post-Fallback Endpoint Beacon

Once an AVB Lite-capable endpoint has fallen back to standard PTP under §2.2, it no longer takes part in the gPTP `Pdelay_{Req,Resp,Resp_Follow_Up}` exchange, and therefore stops sending the Endpoint Declaration TLV defined in §2.1. Without that TLV, peers still operating in gPTP mode can miss the §2.2 condition 1 signal, which leaves the network in a mixed state.

To prevent this, every AVB Lite-capable endpoint operating in standard PTP mode after fallback shall periodically send an "endpoint beacon" frame: a `Pdelay_Req` PDU carrying the Endpoint Declaration TLV from §2.1, sent once every 3 seconds. The interval between beacons shall not exceed the §2.2 condition 2 evaluation window (nine Pdelay_Req attempts at the nominal 1 s interval, about 9 s), so that a peer within its arming window is guaranteed to receive at least one beacon, with margin, within that window.

The beacon `Pdelay_Req` shall be sent to the gPTP destination MAC address `01:80:C2:00:00:0E` (the bridge-group multicast address), not to the standard PTP destination, whatever the transmitter's current PTP profile, so that peers still operating in gPTP mode receive it at the address on which they are listening.

The beacon `Pdelay_Req` is informational only:

- It is sent to the bridge-group multicast address `01:80:C2:00:00:0E`.
- The transmitting endpoint shall not expect, track, or process any `Pdelay_Resp` to a beacon frame.
- The beacon shall set `messageType` to `PDELAY_REQ`, with the gPTP `SDOID_GPTP` flag, so that receivers in gPTP mode parse it as a normal `Pdelay_Req`.
- The beacon's `sequenceId` shall continue the endpoint's `Pdelay_Req` sequence, so that packet captures remain coherent; no response is matched to it.
- A receiver in gPTP mode that receives the beacon shall treat it exactly as it treats a §2.1 Endpoint Declaration TLV in any other Pdelay message: the §2.2 condition 1 signal fires, and that receiver also falls back.

Endpoints in gPTP mode are not required to send beacon frames, because the §2.1 TLV in their normal `Pdelay_{Req,Resp,Resp_Follow_Up}` traffic is sufficient. The beacon exists only to keep the §2.2 condition 1 signal present after fallback has stopped the normal Pdelay exchange.

### 2.4 Mode Reporting

Every AVB Lite-capable endpoint shall report its operating mode to controllers through the AVB Lite status query, an IEEE 1722.1 AECP `VENDOR_UNIQUE_COMMAND` / `VENDOR_UNIQUE_RESPONSE` exchange that uses the same MA-S OUI as CVU SRP (§6), with sub-protocol identifier `0x003`:

| Bits  | Field | Value |
|-------|-------|-------|
| 47 to 12 | MA-S OUI | `0x8C1F6436C` |
| 11 to 0  | Sub-protocol identifier | `0x003` |

On the wire, this is encoded as 6 bytes: `8C 1F 64 36 C0 03`.

After `protocol_id`, the command and the response both begin with the same fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 0 | 2 | `u` (bit 15), `command_type` (bits 14 to 0) | `u` is 1 in an unsolicited response; `command_type` is `0x0000`, GET_LITE_STATUS (`0x0001` is SET_LITE_CONFIG, described below) |
| 2 | 2 | `avb_interface_index` | The AVB_INTERFACE descriptor to which the status applies |

The command carries no further fields. The response continues:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 4 | 1 | `flags` | Bit 0 CAPABLE: the endpoint supports AVB Lite. Bit 1 ACTIVE: the interface is operating in AVB Lite. Bit 2 OFFSET_VALID: `offset_from_grandmaster` contains a measurement. Bit 3 EGRESS_VALID: `committed_egress` is maintained. Bit 4 ESCALATION_ALLOWED: talkers on the interface may escalate streams to multicast (§6). All other bits are zero. |
| 5 | 1 | `fallback_reason` | The reason the interface is operating in AVB Lite: 0, none (standard AVB); 1, an Endpoint Declaration TLV was received (§2.2 condition 1); 2, nine `Pdelay_Req` went unanswered (condition 2); 3, two or more responders answered one `Pdelay_Req` (condition 3); 4, configured by the operator or a controller |
| 6 | 1 | `ptp_profile` | 0, IEEE 802.1AS gPTP; 1, the AVB Lite PTP profile (§5) |
| 7 | 1 | `ptp_domain` | The PTP domain number |
| 8 | 2 | `media_vlan_id` | The media VLAN (§7), or 0 when media frames carry only a priority or are sent untagged |
| 10 | 1 | `unicast_fanout_limit` | The maximum number of listeners to which the talker sends a stream unicast; beyond this limit, the talker escalates the stream if escalation is allowed, or otherwise refuses further listeners (§6). 0 for a listener-only endpoint |
| 11 | 1 | reserved | 0 |
| 12 | 4 | `link_speed` | The negotiated link speed of the interface in Mb/s, updated after any renegotiation, or 0 if it is not known |
| 16 | 4 | `committed_egress` | The bandwidth, in kb/s, of the admitted streams that the interface sends, with each unicast copy counted, as the §6 admission rule counts it |
| 20 | 8 | `grandmaster_identity` | The clock identity of the grandmaster that the endpoint follows |
| 28 | 4 | `offset_from_grandmaster` | The servo's most recent offset from the grandmaster, in nanoseconds, signed |

The `status` of the response is SUCCESS; NO_SUCH_DESCRIPTOR for an `avb_interface_index` that the endpoint does not have; or NOT_IMPLEMENTED from an endpoint that does not support AVB Lite. An endpoint shall respond within the AECP command timeout.

An endpoint shall send the response unsolicited, with `u` set, to each controller registered for unsolicited notifications (IEEE 1722.1-2021 REGISTER_UNSOLICITED_NOTIFICATION) whenever any field other than `offset_from_grandmaster` changes, and whenever the offset crosses the §9 alarm threshold of 50 µs in either direction. A controller that wants to follow the offset more closely polls the query; polling once every 5 s is enough for the §9 alarm.

#### Configuration

The same protocol carries SET_LITE_CONFIG (`command_type` `0x0001`), which a controller uses to configure how an interface runs AVB Lite. The command and the response both carry:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 0 | 2 | `u` (bit 15), `command_type` (bits 14 to 0) | `u` is 0; `command_type` is `0x0001`, SET_LITE_CONFIG |
| 2 | 2 | `avb_interface_index` | The AVB_INTERFACE descriptor to configure |
| 4 | 1 | `config_flags` | Bit 0 ESCALATION_ALLOWED: talkers on the interface may escalate streams to multicast (§6). All other bits are zero. |
| 5 | 3 | reserved | 0 |

The response carries the configuration that the interface has after the command. Its `status` is SUCCESS; NO_SUCH_DESCRIPTOR for an `avb_interface_index` that the endpoint does not have; BAD_ARGUMENTS if a reserved bit is set; ENTITY_ACQUIRED or ENTITY_LOCKED if another controller has acquired or locked the entity, as for the AEM SET commands; or NOT_IMPLEMENTED from an endpoint that does not support AVB Lite. The configuration shall persist across restarts. Escalation shall not be allowed until a controller or the operator allows it. Any change shall be reported with an unsolicited GET_LITE_STATUS response.

### 2.5 Start-up Sequences (informative)

This section shows how §2.2 and §2.3 apply in practice after a link-up, and how an endpoint can keep start-up short. It adds no requirements.

#### What sets the pace

- **The decision.** Conditions 1 and 3 fire on evidence that the endpoint receives: an Endpoint Declaration TLV, or a second responder to one `Pdelay_Req`. With `Pdelay_Req` sent once per second, this happens within the first Pdelay cycle when peers are in gPTP mode, or within 3 s when a peer that has fallen back announces itself only through its §2.3 beacon. Condition 2 waits for nine requests to go unanswered, about 9 s, and is the slowest path.
- **The PTP start.** Whichever profile the endpoint operates in, its PTP must then synchronize to the grandmaster. In gPTP, this takes a few Pdelay exchanges before the port is asCapable, followed by the grandmaster's Announce and Sync messages. In the AVB Lite PTP profile, it takes the grandmaster's Announce and Sync messages, with no peer delay measurement. Either takes a few seconds, depending on the implementation; these times are referred to here as *T*<sub>gPTP</sub> and *T*<sub>Lite</sub>.
- **A switch of profile.** Moving between gPTP and the AVB Lite PTP profile restarts PTP from its initial state, so each switch adds that start-up time again. An endpoint that switches profiles twice during start-up incurs that delay twice.

#### The cases

Each row begins at a link-up, with the endpoint in gPTP mode as §2.2 arms it.

| Network at link-up | What the endpoint hears | Decision | In sync after |
|---|---|---|---|
| An 802.1AS bridge | One responder to each `Pdelay_Req`, with no TLV; the bridge also sends its own `Pdelay_Req`, once a second | Stays in gPTP | *T*<sub>gPTP</sub> |
| A non-AVB switch, with an AVB Lite endpoint that has already fallen back | That endpoint's beacon | Condition 1, within 3 s | at most 3 s + *T*<sub>Lite</sub> |
| A non-AVB switch, with AVB Lite endpoints starting together | The other endpoints' `Pdelay_Req` and `Pdelay_Resp` messages, carrying the TLV | Condition 1, within about 1 s | about 1 s + *T*<sub>Lite</sub> |
| A non-AVB switch, with two or more gPTP devices that are not AVB Lite endpoints | Two or more responders to one `Pdelay_Req` | Condition 3, within about 1 s | about 1 s + *T*<sub>Lite</sub> |
| A non-AVB switch, with exactly one gPTP device that is not an AVB Lite endpoint, and no AVB Lite endpoint | One responder, with no TLV | Stays in gPTP, with that device as its peer; a later beacon still triggers fallback | *T*<sub>gPTP</sub> |
| A switch that filters `01:80:C2:00:00:0E`, or no other device on the link | No responder | Condition 2, after about 9 s | about 9 s + *T*<sub>Lite</sub> |

In the third row, endpoints that start together detect each other within one Pdelay cycle instead of waiting for a beacon, because an endpoint in gPTP mode carries the TLV in its own Pdelay messages (§2.1).

#### Keeping start-up short

1. **Start gPTP at link-up.** The conditions are evaluated on gPTP's own Pdelay exchange, so no time is lost behind a bridge, and on a non-AVB switch the evidence usually arrives within the first second or two.
2. **Act on evidence at once.** A TLV or a second responder is enough to decide without further waiting; only condition 2 has to wait for its full window.
3. **Evaluate without leaving the AVB Lite PTP profile.** An endpoint that is re-armed while it is already running the AVB Lite PTP profile, for example after a restart of its PTP (§2.2.1) or after its cable is moved from one switch to another, need not leave that profile to evaluate the conditions. A beacon or any other TLV keeps it in that profile. Because an AVB bridge port sends a `Pdelay_Req` once a second, a single gPTP peer sending `Pdelay_Req` without the TLV indicates a bridge. Two or more such peers show that a switch is flooding `01:80:C2:00:00:0E`, which the endpoint may treat as condition 3, and no such peer within about 9 s corresponds to condition 2. If the endpoint starts gPTP as soon as it hears that single peer, while still listening for a beacon, *T*<sub>gPTP</sub> overlaps the rest of the beacon interval. Behind a bridge, the endpoint is then in sync about 1 s + *T*<sub>gPTP</sub> after re-arming, instead of after a full beacon interval followed by *T*<sub>gPTP</sub>.
4. **Correct a wrong guess at once.** If an endpoint that moved to gPTP early then receives a TLV, it returns to the AVB Lite PTP profile immediately, without waiting for any rate limit it applies to profile switches; the §2.2 latch then keeps it in that profile.

#### Example timelines

Behind an 802.1AS bridge:

```
0 s        link-up; gPTP starts; fallback evaluation armed
within 1 s the bridge's Pdelay_Req heard and answered; the endpoint's
           own first Pdelay_Req answered by one responder, no TLV
a few s    asCapable; the bridge's Announce and Sync; grandmaster chosen
T(gPTP)    in sync; still in gPTP
```

On a non-AVB switch, where the grandmaster is an AVB Lite endpoint that has fallen back:

```
0 s        link-up; gPTP starts; fallback evaluation armed
within 3 s the grandmaster's beacon carries the TLV: condition 1
           PTP restarts in the AVB Lite PTP profile; CVU SRP declarations
+T(Lite)   in sync; link-speed correction from the Grandmaster Link TLV
```

Resuming after a restart of the endpoint's PTP, when its last profile was the AVB Lite PTP profile and its cable is now connected to an 802.1AS bridge:

```
0 s        re-armed while still in the AVB Lite PTP profile
within 1 s the bridge asks for peer delay, no TLV: one gPTP peer
           gPTP starts at once, while listening for a beacon
3 s        no beacon: no AVB Lite endpoint has fallen back on this link
1 s+T(gPTP) in sync in gPTP
```

---

## 3. Bridging Between AVB and AVB Lite Domains

A system may bridge traffic between a standard AVB domain and an AVB Lite domain using an explicit gateway or boundary device.

The gateway is responsible for translating between the assumptions of the two domains, including:

- Clock-domain adaptation between 802.1AS/gPTP and the AVB Lite PTP profile.
- Admission-control translation between MSRP on the AVB side and CVU SRP declarations (§6) on the AVB Lite side.
- QoS mapping between AVB SR classes and AVB Lite 802.1p traffic classes.
- VLAN ID translation where the AVB and AVB Lite domains use different VLAN IDs or where one side is untagged.
- Stream lifecycle coordination so that connection state is consistent on both sides.
- Presentation-time offset adjustment for the combined AVB and AVB Lite path latency.

Bridging shall be explicit. Endpoints shall not assume that AVB and AVB Lite domains are directly interoperable without a gateway that provides these translation functions. VLAN identity is local to each domain and shall not be assumed to be the same on both sides of the gateway.

---

## 4. Differences From 802.1BA-2011

| 802.1BA component | Over non-AVB switches | What AVB Lite does |
|-------------------|-----------------------|--------------------|
| 802.1AS (gPTP) | Not available: switches neither terminate nor timestamp PTP | The AVB Lite PTP profile, end to end over Layer-2 Ethernet, with hardware timestamping at the endpoints (§5) |
| 802.1Qat (MSRP) | Not available: no bridge registers declarations or checks its ports | CVU SRP (§6): the same declarations, exchanged between endpoints in AECP messages; talkers check their egress and listeners their ingress |
| 802.1Qav (FQTSS / credit-based shaper) | Not available | Pacing at the talker (§6) and, on enhanced networks, strict-priority queueing via 802.1p (§7) |
| 802.1Q VLAN / SR class A & B | Kept, with adjustments | Media streams use a configurable VLAN ID (default 2, or 0 for priority only); Class A and Class B both map to 802.1p priority 5 |
| AVTP (1722) stream format | Unchanged | None |
| ATDECC (1722.1) discovery/control | Unchanged | None |
| Stream Reservation Class latency targets | Relaxed | See [§7 Forwarding & QoS](#7-forwarding--qos) |
| Bandwidth limit: 75% of link | Kept | Checked by talkers and listeners on their own links (§6), not by switches |

---

## 5. Timing: AVB Lite PTP Profile

AVB Lite defines a media-oriented IEEE 1588 PTP profile that uses Layer-2 Ethernet transport and adopts the media-alignment goals of SMPTE ST 2059-2 where they apply. The profile does not claim strict conformance to SMPTE ST 2059-2.

Required profile behavior:

- **Protocol:** IEEE 1588 PTP. All devices in an AVB Lite timing domain shall use this AVB Lite PTP profile.
- **Transport:** PTP shall use Layer-2 Ethernet transport within an AVB Lite timing domain, sent to `01:1B:19:00:00:00` with `transportSpecific` set to 0. UDP/IP PTP transport shall not be used unless explicitly specified by a future profile extension.
- **Timescale:** Devices shall use a common PTP timescale for media presentation. Grandmasters should provide valid UTC/TAI offset and time-property information when available.
- **Media alignment:** Audio sample clocks, video frame timing, and AVTP presentation times shall be derived from the PTP-disciplined clock, so that independently transported streams can be phase-aligned at receivers.
- **Timestamping:** Hardware timestamping is mandatory at all endpoints, at the NIC or PHY level. Switches are not required to be boundary clocks or transparent clocks.
- **Sync interval:** 125 ms (log -3) for Sync, and 1 s for Announce. Sync shall be sent at that interval on average, not merely advertised with it.
- **Delay request interval:** 1 s (log 0), as both the minimum and the maximum. A grandmaster shall advertise `logMessageInterval` 0 in every `Delay_Resp`, and followers send `Delay_Req` no faster than that on average (IEEE 1588-2019, 7.7.2.4). The grandmaster therefore answers one `Delay_Req` per follower per second, which is the load counted in §1.
- **One-step and two-step:** A clock may be either one-step or two-step; endpoints shall be able to follow both.
- **Delay mechanism:** End-to-end delay measurement shall be supported. Peer-to-peer delay measurement is outside this profile.
- **Unicast delay requests:** A grandmaster-capable endpoint shall support mixed multicast/unicast operation (IEEE 1588-2019, 16.9), answering a unicast `Delay_Req` with a unicast `Delay_Resp`. A follower should send its `Delay_Req` messages unicast, to the MAC address from which the grandmaster's Announce came, and should send them multicast again if no `Delay_Resp` arrives in reply. Announce, Sync and Follow_Up stay multicast. As a result, endpoints no longer receive the delay exchanges of every other endpoint.
- **Servo:** A PI controller with outlier rejection. A Kalman filter is recommended on networks of more than 3 hops.
- **QoS marking for PTP:** Endpoints should send PTP priority-tagged (VLAN ID 0 with 802.1p priority 7), and shall accept PTP both when it is tagged that way and when it is untagged. A platform that cannot tag PTP sends it untagged; on an enhanced network, its PTP messages then wait in the default queue, and its synchronization degrades under load. A switch may also remove the tag, in which case the priority might take effect at the first switch only ([Priority tags](#priority-tags)).
- **Best Timetransmitter Clock Algorithm:** Standard BTCA. Default `priority1` values follow IEEE 802.1AS-2020, Table 8-1: 246 for an endpoint that its manufacturer intends to be grandmaster, 248 for other grandmaster-capable endpoints that remain on the network, 250 for transient ones such as laptops, and 255 for an endpoint that cannot be grandmaster. The default `priority2` is 248. Operators may set `priority1` and `priority2` to fix which device becomes grandmaster.
- **Domain:** The PTP domain number shall be configurable, with a default of 0. All devices participating in the same AVB Lite media system shall use the same PTP domain.

### Link-speed asymmetry

End-to-end delay measurement assumes that a message takes the same time in each direction. A store-and-forward switch holds each frame for as long as the frame takes to be received at the speed of its incoming link, so if the grandmaster and an endpoint are linked at different speeds, the two directions take different times. Sync and `Delay_Req` are minimum-size frames of the same length L: 64 octets untagged, or 66 priority-tagged. The holding times at the intermediate links therefore cancel, whatever the number of hops, and the difference comes from the two end links alone:

`delayAsymmetry = 4 × L × (1 / R_gm − 1 / R_local)` seconds, where L is in octets, the link speeds R are in bit/s, and `delayAsymmetry` is as IEEE 1588-2019, 7.4.2 defines it: positive when the timetransmitter-to-timereceiver direction takes longer.

Without this correction, an endpoint at 1 Gb/s following a grandmaster at 100 Mb/s would settle with an error of 2.3 µs (L = 64), whatever lies between them. With link speeds of 100 Mb/s or more, the error stays below `4 × L / 100 Mb/s`, which is 2.6 µs.

A grandmaster shall announce its link speed in a Grandmaster Link TLV appended to every Announce it sends:

| Field | Width | Value |
|-------|-------|-------|
| `tlvType` | 2 bytes | `0x8000` (ORGANIZATION_EXTENSION_DO_NOT_PROPAGATE, IEEE 1588-2019, 14.3.2.1) |
| `lengthField` | 2 bytes | `0x000A` (3 + 3 + 4) |
| `organizationId` | 3 bytes | `8C:1F:64` |
| `organizationSubType` | 3 bytes | `36:C0:04` (AVB Lite sub-id `0x004`, Grandmaster Link) |
| `linkSpeed` | 4 bytes | The grandmaster's negotiated link speed in Mb/s |

The TLV uses the do-not-propagate type, one of the two types that IEEE 1588-2019 allows for new organization extensions (14.3.2.1). A boundary clock that does not recognize the TLV therefore does not pass on a stale link speed, and the clocks that follow that boundary clock apply no correction for a grandmaster beyond it.

An endpoint following a grandmaster whose Announce messages carry the TLV shall apply the `delayAsymmetry` above, recomputing it whenever either link speed changes; if the Announce messages do not carry the TLV, the endpoint shall apply no correction. If a switch forwards frames cut-through from the faster link to the slower one, instead of storing them first, at most `4 × L / R_fast` remains uncorrected: 0.26 µs at 1 Gb/s.

### Expected sync performance

For endpoints on enhanced networks, and on baseline networks under light load, with link speeds that are equal or corrected as described above:

| Topology | Expected offset, 1σ | Worst case |
|----------|----------------------|------------|
| Single switch, lightly loaded | < 200 ns | < 1 µs |
| 3 hops, prioritized PTP | 500 ns to 2 µs | 5 µs |
| 5 hops or congested | 2 to 10 µs | 50 µs |

On a baseline network, PTP shares queues with media and best-effort traffic. A frame queued ahead of a Sync or `Delay_Req` delays it by that frame's transmission time, which is 123 µs for a full-size frame at 100 Mb/s. The servo's outlier rejection removes most, but not all, of that delay, and the §9 alarm reports what remains.

---

## 6. Admission Control: CVU SRP

Because there is no bridge to register MSRP declarations, AVB Lite endpoints exchange the same declarations directly, in messages that non-AVB switches forward. This mechanism is called CVU SRP (Common Vendor Unique Stream Reservation Protocol).

All talkers and listeners operating in AVB Lite mode shall support and send these messages, regardless of what other ATDECC features they support.

Two CVU SRP messages are defined:

| CVU SRP message | Purpose |
|-----------------|---------|
| `cvu_srp_talker` | Carries MSRP Talker declarations, including Talker Advertise and Talker Failed. |
| `cvu_srp_listener` | Carries MSRP Listener declarations, including Listener Ready, Listener Ready Failed, and Listener Asking Failed. |

Each CVU SRP message carries a one-octet kind followed by one MSRP message, from its Attribute Type field through its End Mark ([Message format](#message-format)). MSRP declarations therefore travel without the link-local MRP transport, which non-AVB switches may block.

### Vendor-unique protocol identifier

CVU SRP messages are carried as IEEE 1722.1 AECP `VENDOR_UNIQUE_COMMAND` PDUs. The 6-byte (48-bit) `protocol_id` field is built from an IEEE MA-S (36-bit) OUI as follows:

| Bits  | Field | Value |
|-------|-------|-------|
| 47 to 12 | MA-S OUI | `0x8C1F6436C` |
| 11 to 0  | Sub-protocol identifier | `0x002` |

On the wire, this is encoded as 6 bytes: `8C 1F 64 36 C0 02`.

Endpoints shall use this exact `protocol_id` for AVB Lite CVU SRP messages and shall ignore vendor-unique messages with any other `protocol_id`.

### Required behavior

1. **Talker declaration:** A talker shall advertise its available streams in `cvu_srp_talker` messages sent to the Ethernet broadcast destination address `ff:ff:ff:ff:ff:ff`, VLAN-tagged in the media VLAN (see [Stream transport addressing](#stream-transport-addressing), item 5). It shall send a `cvu_srp_talker` message unicast only to refuse a listener (item 10).
2. **Listener declaration:** A listener shall send `cvu_srp_listener` unicast to the source MAC address of the received talker declaration, VLAN-tagged in the media VLAN.
3. **Leave behavior:** Listener leave and talker withdrawal use the corresponding MSRP declaration semantics carried in the appropriate CVU SRP message.
4. **Payload compatibility:** MSRP attribute contents and declaration types follow MSRP, as [Message format](#message-format) and [Declaration content](#declaration-content) set out.
5. **Admission rule, talker:** A talker shall not start or continue a stream if doing so would take the committed egress utilization of its transmitting interface above 75%, with each unicast copy counted. It shall refuse the listener that would take its committed egress past that limit, with failure code 1, Insufficient bandwidth (item 10).
6. **Admission rule, listener:** A listener shall not declare Ready for a stream if receiving it would take the streams it is Ready for, each counted by its talker's TSpec, above 75% of its link bandwidth; instead, it shall declare Asking Failed. Streams from several talkers converge on the switch port toward a listener, and no bridge checks that port. Links between switches are not visible to endpoints; the operator keeps the media they carry within 75% of their bandwidth (§7).
7. **Refresh and timeout:** Talkers and listeners shall send, refresh, withdraw and age out declarations as [Declaration timing](#declaration-timing) sets out.
8. **Pacing:** In each class measurement interval (125 µs for Class A, 250 µs for Class B), a talker shall send no more than `MaxIntervalFrames` frames of each copy of a stream, spaced evenly rather than back to back, and shall interleave the copies and streams it sends. Because the network has no shaper, it is the talker's own pacing that keeps a stream's frames from arriving at a switch in bursts.
9. **Endpoint link:** An endpoint shall not advertise Energy-Efficient Ethernet (IEEE 802.3az) on its own link, and shall neither advertise nor act on PAUSE (IEEE 802.3x flow control). An endpoint controls only its own link, but this rule keeps EEE wake-up delays and pause stalls off every endpoint link, including links to an unmanaged switch.
10. **Refusing a listener:** A talker that cannot serve a listener shall inform only that listener, just as an MSRP bridge changes Talker Advertise to Talker Failed only on the port toward a listener it cannot serve. The talker shall send a `cvu_srp_talker` declaration of Talker Failed for the stream to the listener's MAC address, carrying a failure code from IEEE 802.1Q-2022 Table 46-15, while its broadcast declaration remains Talker Advertise for every other listener. For the listener to which it is sent, the talker's unicast declaration takes precedence over its broadcast declaration until the talker withdraws it with `Lv` or it ages out ([Declaration timing](#declaration-timing)). Once the talker can serve the listener, it shall withdraw the unicast declaration. The listener shall report the failure code as it would report an MSRP failure.

There is no in-network shaper or policer to catch a misbehaving talker.

### Message format

A CVU SRP message is an AECP `VENDOR_UNIQUE_COMMAND` whose header carries:

| Field | Value |
|-------|-------|
| `target_entity_id` | 0: the message is addressed by MAC address, not to an entity |
| `controller_entity_id` | The entity ID of the declaring endpoint |
| `sequence_id` | Incremented by one for each CVU SRP message the endpoint sends |
| `protocol_id` | `8C 1F 64 36 C0 02` |

and whose payload is:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 0 | 1 | `message_kind` | The MSRP attribute type of the declarations it carries: 1 Talker Advertise or 2 Talker Failed (`cvu_srp_talker`); 3 Listener (`cvu_srp_listener`) |
| 1 | n | MSRP message | One MSRP message of that attribute type, from its AttributeType through its own EndMark. The MRPDU's ProtocolVersion, which precedes the message, and the MRPDU's final EndMark, which follows it, are omitted. The message may carry declarations for several streams. |

CVU SRP commands receive no response. A `target_entity_id` of 0 identifies no entity, so the Vendor Unique entity state machine of IEEE 1722.1-2021 (9.6.5) would neither process nor answer them. Endpoints instead handle them by their `protocol_id`, outside that state machine, and send no response. MRP has no acknowledgement either: reliability comes from the repetition and refresh described in [Declaration timing](#declaration-timing). Receivers shall ignore `VENDOR_UNIQUE_RESPONSE` messages with this `protocol_id`, which earlier implementations sent.

### Declaration content

Talker declarations carry the MSRP DataFrameParameters and TSpec as follows:

- **`destination_address`:** the address to which the stream's frames are currently sent. It is `00:00:00:00:00:00` while the talker sends the stream unicast to each listener's own address, and the stream's multicast address (MAAP-allocated) once the stream has escalated ([Stream transport addressing](#stream-transport-addressing) item 3). Listeners, controllers and other endpoints determine the transport mode from this field. A change from one to the other is a new declaration: the talker sends it with the MRP New event, immediately and again JoinTime later, and receivers replace the stream's registration with it. (An MSRP bridge refuses such a change for a registered stream, with IEEE 802.1Q-2022 Table 46-15 failure code 16; between AVB Lite endpoints, the new declaration replaces the old one.)
- **`vlan_identifier`:** the media VLAN (§7).
- **`MaxFrameSize`, `MaxIntervalFrames`:** the values for one copy of the stream.
- **`PriorityAndRank`:** priority 5 (§7), whatever SR class the stream belongs to; rank 1, or 0 for an emergency stream.
- **`AccumulatedLatency`:** the talker's own latency, as in MSRP. Because no switch adds to it, it does not describe the path latency; presentation offsets are taken from the §7 latency targets.
- **Talker Failed:** MSRP failure codes. The Bridge ID in the FailureInformation contains the failing endpoint's MAC address, preceded by a priority of 0.

Listener declarations carry the stream ID and use the four MSRP listener states: Ignore, Asking Failed, Ready and Ready Failed.

### Declaration timing

CVU SRP keeps the MRP timers (IEEE 802.1Q-2022, Table 10-7 and 10.7.11) and their functions, adapted from a shared link to messages exchanged between endpoints:

| Timer | Value | Use in CVU SRP |
|-------|-------|----------------|
| JoinTime | 200 ms | A new or changed declaration is sent immediately and again 200 ms later, just as an MRP applicant sends two Joins. |
| LeaveTime | 600 to 1000 ms | A receiver removes a declaration this long after receiving its `Lv`, unless a Join for it arrives first, as an MRP registrar does. A withdrawn declaration is sent once, with `Lv`. |
| LeaveAllTime | 10 s | Each endpoint sends all its declarations again, twice and JoinTime apart, each time a timer expires; the timer is started at a random value from LeaveAllTime to 1.5 × LeaveAllTime (10 to 15 s). This matches how an MRP participant redeclares after a LeaveAll. |
| Age-out | 16 s | A receiver removes a declaration that has not been sent again within 1.5 × LeaveAllTime + LeaveTime, which is the longest time MRP keeps a registration whose declarant has gone silent. |

The MRP PeriodicTime is not used. A refresh every 10 to 15 s is also well within the address ageing time of switches (300 s by default), on which [Stream transport addressing](#stream-transport-addressing) item 5 relies.

### Stream transport addressing

AVB Lite media streams are **unicast by default**. A talker shall not transmit
a stream to a multicast destination address except through the escalation
path in item 3 below. On non-AVB switches, multicast-addressed streams are
flooded to every port of the broadcast domain (there is no MSRP pruning, and
IGMP snooping does not apply to non-IP L2 multicast), which degrades every
attached device and any Wi-Fi segment. Unicast confines each stream to the
path that the switches have learned toward its listener.

Required behavior:

1. **Unicast required by default:** A talker shall transmit each admitted
   stream as unicast to the listener's MAC address, learned from the source
   MAC address of that listener's `cvu_srp_listener` declaration. The AVTP
   `stream_id` is unchanged and still identifies the stream; the
   destination MAC address serves only for transport addressing.
2. **Multiple listeners:** A talker that supports more than one listener per
   stream shall send a separate unicast copy of the stream's frames to each
   listener, up to a talker-defined fan-out limit (minimum 1, recommended 5).
   Bandwidth admission (§6 item 5) counts each copy against the 75% egress budget.
3. **Multicast escalation:** Beyond its unicast fan-out limit, a talker
   shall escalate the stream to a multicast destination address (MAAP-allocated)
   only if escalation is allowed on its interface (§2.4, Configuration),
   which by default it is not. Otherwise, it shall refuse each further listener
   with failure code 2, Insufficient Bridge resources (§6 item 10). An
   escalated stream shall return to unicast once its Ready listeners again fit
   within the fan-out limit. The talker's `cvu_srp_talker` declaration
   shall always show the current mode
   ([Declaration content](#declaration-content)): `00:00:00:00:00:00` while
   the stream is sent unicast, or the multicast address once it has
   escalated. To escalate, a talker shall declare the multicast address and
   move the stream's frames to that address JoinTime later, by which time
   its listeners have received the declaration. To return to unicast, it shall
   first move the frames back to each listener's own address and then
   declare `00:00:00:00:00:00`. Listeners shall follow the declared address and
   update their address filtering without tearing down the stream.
   Escalation should be allowed only where the media VLAN is confined, on an
   isolated segment or at a managed-switch boundary, because a non-AVB
   switch floods an escalated stream to every port in the domain.
4. **Listener behavior:** Listeners shall accept stream frames sent to their own
   MAC address and, while the talker declares a multicast address, frames
   sent to that address. They shall match streams by `stream_id`.
5. **Address learning:** Endpoints shall transmit their CVU SRP declarations
   VLAN-tagged in the media VLAN. Otherwise, switches with independent
   (per-VLAN) MAC learning would never see a listener's source address in
   the stream VLAN, and would flood the talker's unicast stream frames to
   every port as unknown-unicast traffic, silently defeating unicast
   transport. The periodic CVU SRP refresh is also the keep-alive
   for the switches' filtering databases, well within typical switch ageing
   times.

MAAP address acquisition is required only when multicast escalation is used.

---

## 7. Forwarding & QoS

### VLAN and priority model

- **PTP:** priority-tagged (VLAN ID 0 with 802.1p priority 7) if the endpoint can tag it (§5); otherwise untagged.
- **Media streams:** VLAN-tagged in the media VLAN with 802.1p priority 5.
- **CVU SRP messages:** tagged in the same way as media streams, in the media VLAN with priority 5, so that switches learn listeners' addresses in the VLAN that the streams use ([Stream transport addressing](#stream-transport-addressing), item 5).
- **Other ATDECC messages and MAAP:** untagged, as in AVB, with no 802.1p priority requirement.

The media VLAN ID shall be configurable, and every AVB Lite device in a system uses the same media VLAN ID:

- **2 (default):** as in AVB. Unmanaged switches forward VLAN 2 frames unchanged. Managed switches shall carry VLAN 2 on media ports, or they drop the frames; in return, the VLAN keeps media separate from other traffic.
- **0:** the frames carry only their priority and remain in each port's untagged VLAN. This works on any switch without VLAN configuration and keeps priority 5, but media and other traffic share a VLAN.

Untagged media streams may be supported on simple networks, but they carry no priority; VLAN 0 is preferred on such networks.

An endpoint shall receive frames in the media VLAN for as long as it runs AVB Lite, whether or not it is listening to a stream, because other endpoints' CVU SRP messages arrive there: both their talkers' broadcast declarations and the listeners' declarations sent to it. While VLAN filtering is on, many network interfaces drop, in hardware, frames of any VLAN that nothing on the computer has registered; the Intel I210 does so by default. An endpoint with such an interface shall add the media VLAN to the interface's filter, or turns the filter off, as promiscuous reception does on some interfaces. Otherwise, it hears none of the other endpoints' talkers or listeners.

### Priority tags

A priority tag (VLAN ID 0) does not always survive a switch. A VLAN-aware switch assigns a frame tagged with VLAN ID 0 to the untagged VLAN of the receiving port, and a port that sends that VLAN untagged forwards the frame without a tag: the frame's priority applies at that switch and is lost beyond it. Some unmanaged switches behave in the same way. A frame tagged with any other VLAN ID, including the media VLAN 2, keeps its tag. On the bench on which this profile was checked, an unmanaged switch delivered an endpoint's PTP messages, sent with VLAN ID 0 and priority 7, untagged, while the same endpoint's VLAN 2 media frames kept their tags. Therefore:

- Receivers shall accept PTP both untagged and priority-tagged, and, with media VLAN 0, shall also accept untagged media frames.
- Media VLAN 2 keeps priority 5 across every switch; media VLAN 0 keeps it only as far as the first switch.
- PTP's priority 7 applies only as far as the first switch, unless the switches themselves give PTP its priority ([Enhanced networks](#enhanced-networks-managed-switch-configuration), item 1).

### Baseline networks: unmanaged switches

AVB Lite assumes only the behavior of common unmanaged switches in their default configuration:

- **Tagged frames:** forwarded unchanged, up to 1522 octets, with addresses learned regardless of VLAN; a priority tag may be removed ([Priority tags](#priority-tags)).
- **Multicast:** flooded to every port. Flooding delivers PTP sent to `01:1B:19:00:00:00`, ATDECC sent to `91:E0:F0:01:00:00`, and escalated streams.
- **`01:80:C2:00:00:0E`:** flooded or filtered; fallback handles either case (§2.2).
- **Queueing:** anything from no prioritization to a fixed 802.1p or DSCP mapping, with strict or weighted scheduling. Tags have no effect on switches that ignore priority and take effect on switches that honor it.
- **EEE and flow control:** often enabled and not configurable. Endpoints keep both off their own links (§6); links between unmanaged switches may still use them.

What a baseline network provides:

- Fallback, admission, unicast confinement and synchronization work as on an enhanced network.
- The latency targets below and the §5 sync figures are met while best-effort traffic on the ports and links that carry media stays light. Nothing gives media or PTP precedence, so a bulk transfer to a port that also carries media can queue media and PTP frames behind it, delaying them by up to the time needed to drain the switch's buffer: milliseconds on small switches. Listeners count the late frames, and the §9 alarm reports the offset.
- Guidance: keep bulk transfers off ports and links that carry media; if that is not possible, use Class B presentation offsets or an enhanced network.

### Enhanced networks: managed switch configuration

On every switch port that carries AVB Lite media, PTP or CVU SRP, including ports on links between switches:

1. **QoS classification:** by 802.1p (trust CoS) on ingress, not by port or by DSCP alone. If the switch supports it, also assign PTP to the highest queue by its ethertype (`0x88F7`) or destination address (`01:1B:19:00:00:00`), because a previous switch may have removed its priority tag. Alternatively, on links between switches, send each port's untagged VLAN tagged, so that the priority is carried onward ([Priority tags](#priority-tags)).
2. **Scheduling:** strict priority, at least for the queues that PTP and media use. Weighted round robin allows best-effort traffic to delay media.
3. **Priority to queue:** 7 to the highest queue, 5 to the queue below it, and everything else lower. The mapping recommended by IEEE 802.1Q (IEEE 802.1Q-2022, Table 8-5) already does this with three or more queues; with four queues, priorities 6 and 7 go to queue 3, 4 and 5 to queue 2, 2 and 3 to queue 1, and 0 and 1 to queue 0. With two queues, PTP and media share the high queue.
4. **Media VLAN 2:** create VLAN 2, and make every port with an AVB Lite device, and every link between switches, a tagged member of it. Leave each port's untagged VLAN (PVID) unchanged, because ATDECC, MAAP and priority-tagged PTP use it. With media VLAN 0, there is nothing to configure in this step.
5. **Accepted frame types:** all, so that frames tagged with VLAN ID 0 are accepted.
6. **EEE ("Green Ethernet", 802.3az):** off.
7. **Flow control (802.3x):** off.
8. **Unregistered multicast:** flooded. With IGMP snooping enabled, some switches drop multicast traffic that no IGMP report has requested, which here includes PTP, ATDECC and escalated streams; turn off "filter unregistered multicast", or turn off IGMP snooping.
9. **Spanning tree:** endpoint ports configured as edge ports (PortFast), so that a port forwards frames at link-up rather than after the listening and learning states. With classic STP, those states take 30 s and would stop PTP, ATDECC and CVU SRP at every link-up.
10. **Storm control,** where used: broadcast and multicast thresholds set above what AVB Lite sends, including escalated multicast streams, or media ports exempted.
11. **Jumbo frames:** off on media ports. A 9000-octet frame queued ahead of a media frame delays it by 72 µs at 1 Gb/s, or 720 µs at 100 Mb/s.
12. **Address ageing:** the default of 300 s is suitable, because CVU SRP refreshes every 10 to 15 s.

### Traffic classes

| Class | 802.1p | Queue | Use |
|-------|--------|-------|-----|
| PTP | 7 | Highest | Sync, Follow_Up, Delay_Req, Delay_Resp, Announce |
| Media Class A | 5 | High | ≤ 2 ms latency streams |
| Media Class B | 5 | High | ≤ 10 ms latency streams |
| CVU SRP | 5 | High | Admission signaling, address learning |
| Other ATDECC, MAAP | Untagged | Default | Discovery, enumeration, control |
| Best effort | 0 or untagged | Default | Everything else |

### Expected end-to-end latency

The targets below run from the talker's media timestamp to presentation at the listener, on an enhanced network or on a baseline network under light load, with talkers pacing their streams (§6), media within 75% of every link, and any link speed of 100 Mb/s or more. At each switch, a Class A frame waits at most for one full-size frame of lower priority (12,336 bit times: 123 µs at 100 Mb/s, 12 µs at 1 Gb/s) plus one class interval of media queued ahead of it (94 µs at 75%, whatever the speed). The figures are worked out for 100 Mb/s, the slowest link allowed, and the remainder of each figure is the allowance for the endpoints; faster links meet them with margin.

| Hops | Class A target | Class B target |
|------|----------------|----------------|
| 1 | 1.0 ms | 5 ms |
| 3 | 1.5 ms | 6 ms |
| 5 | 2.0 ms | 8 ms |
| 7 | 2.5 ms | 10 ms |

The configured presentation-time offset should be set to the table value for the worst-case path in the network.

---

## 8. Stream Format

AVB Lite does not define a media payload format. Stream formats are defined by the applicable audio, video, clock-reference, or application profile.

General stream requirements:

- Media streams use AVTP (IEEE 1722).
- Stream IDs and presentation time are retained from AVB operation.
- Presentation time in the AVTP header references the PTP-disciplined clock defined by this profile.
- Stream bandwidth and packet rate are advertised in the TSpec of the talker's `cvu_srp_talker` declaration, which admission control counts (§6).

---

## 9. Failure Modes & Mitigations

| Failure | Behavior | Mitigation |
|---------|----------|------------|
| GM clock loss | BTCA elects a new GM; brief offset transient | Servo holdover; typical recovery 200 ms |
| Switch congestion in the media queue | Increased jitter, possible drops | Talkers and listeners refuse admission beyond 75% of their link bandwidth (§6); operator alarm |
| Bulk traffic through a baseline switch | Media and PTP frames queue behind it: late frames, offset excursions | Keep bulk transfers off media ports, or use an enhanced network (§7) |
| Endpoint misbehaving, over-rate | No in-network protection | Pacing at the talker is mandatory (§6); listeners count late and early frames |
| EEE enabled | Sync degrades, audible artifacts | Endpoints keep EEE off their own links (§6); managed switches configured as §7 specifies |
| PTP packets deprioritized by a misconfigured switch | Sync collapses | Continuous offset monitoring; alarm at > 50 µs sustained |
| Media VLAN missing on a managed switch | Media and CVU SRP dropped at the port; listeners never settle | Configure as §7 specifies, or use media VLAN 0 |
| Media VLAN filtered by an endpoint's own interface | The endpoint receives no CVU SRP: its talkers find no listeners, and its listeners find no talkers | The endpoint adds the media VLAN to its interface's filter, or turns the filter off (§7) |
| Unregistered multicast filtered (IGMP snooping) | PTP and ATDECC lost: endpoints free-run, entities disappear | Flood unregistered multicast (§7) |
| More listeners than a talker's fan-out limit, escalation not allowed | The additional listeners are refused with Talker Failed, failure code 2 | Allow escalation where the media VLAN is confined (§2.4, §6), or use a talker with a higher fan-out limit |
| Priority tags removed by a switch | PTP, and media in VLAN 0, lose their priority beyond the first switch | Use media VLAN 2; on managed switches, classify PTP by ethertype (§7) |
| Mixed link speeds | Constant offset of up to 2.6 µs between endpoints | Grandmaster Link TLV correction (§5) |

---

## 10. Conformance

A device is AVB Lite conformant if it meets the following requirements.

In the Status column, M is mandatory, R is recommended and O is optional.

| ID | Requirement | Status | Reference |
|----|-------------|--------|-----------|
| LITE-01 | Implements the AVB Lite PTP profile over Layer-2 Ethernet with hardware timestamping, follows PTP whether it is tagged or untagged, and applies the link-speed correction when the grandmaster announces its link speed | M | [§5](#5-timing-avb-lite-ptp-profile) |
| LITE-02 | Marks media streams and CVU SRP with the VLAN and 802.1p values in §7, and also marks PTP if the platform can tag it | M | [§7](#7-forwarding--qos) |
| LITE-03 | Paces each stream it sends as specified in §6 | M | [§6](#6-admission-control-cvu-srp) |
| LITE-04 | Supports the `cvu_srp_talker` and `cvu_srp_listener` messages with the format and timing of §6, admits streams against its own link (egress as a talker, ingress as a listener), and, as a talker, refuses a listener it cannot serve with a unicast Talker Failed declaration | M | [§6](#6-admission-control-cvu-srp) |
| LITE-05 | Answers GET_LITE_STATUS and SET_LITE_CONFIG, and escalates a stream to multicast only if escalation is allowed | M | [§2.4](#24-mode-reporting) |
| LITE-06 | Keeps EEE and PAUSE off its own link | M | [§6](#6-admission-control-cvu-srp) |
| LITE-07 | Sends the Grandmaster Link TLV in its Announce messages, if it can be grandmaster | M | [§5](#5-timing-avb-lite-ptp-profile) |
| LITE-08 | Maintains presentation-time accuracy within ±2× the sync target of §5 under nominal load | M | [§5](#expected-sync-performance) |
| LITE-09 | Appends the Endpoint Declaration TLV to every `Pdelay_Req`, `Pdelay_Resp` and `Pdelay_Resp_Follow_Up` it sends, and recognizes the TLV with a `tlvType` of either `0x8000` or `0x0003` | M | [§2.1](#21-endpoint-declaration-tlv) |
| LITE-10 | Evaluates the three fallback conditions from every link-up for as long as the link is up, falls back to AVB Lite when the first of them fires, and then stays in AVB Lite, without MSRP reservations, until the next link-up or an external restart of its PTP | M | [§2.2](#22-fallback-conditions) |
| LITE-11 | Stays in standard AVB operation while none of the fallback conditions is met, unless the operator or a controller configures it otherwise | R | [§2.2](#22-fallback-conditions) |
| LITE-12 | After fallback, sends a beacon `Pdelay_Req` carrying the Endpoint Declaration TLV to `01:80:C2:00:00:0E` every 3 s, formed as a gPTP `Pdelay_Req` that continues its `sequenceId` sequence, and neither expects nor processes a response to it | M | [§2.3](#23-post-fallback-endpoint-beacon) |
| LITE-13 | Sends the GET_LITE_STATUS response unsolicited to each registered controller when any field other than `offset_from_grandmaster` changes, including after a change of configuration, and when the offset crosses 50 µs in either direction | M | [§2.4](#24-mode-reporting) |
| LITE-14 | Keeps the SET_LITE_CONFIG configuration across restarts, and does not allow escalation until a controller or the operator allows it | M | [§2.4](#24-mode-reporting) |
| LITE-15 | As a talker, sends each admitted stream unicast to the MAC address of each listener, one copy per listener up to its fan-out limit, returns an escalated stream to unicast once its Ready listeners fit within that limit, and declares the destination address currently in use, changing the declaration and the frames in the order given for each direction | M | [Stream transport addressing](#stream-transport-addressing) |
| LITE-16 | As a listener, accepts stream frames sent to its own MAC address and, while the talker declares a multicast address, frames sent to that address, matches streams by `stream_id`, and follows a change of the declared address without tearing down the stream | M | [Stream transport addressing](#stream-transport-addressing) |
| LITE-17 | Has a configurable media VLAN ID, with a default of 2, and accepts 0 for priority-only tagging | M | [§7](#7-forwarding--qos) |
| LITE-18 | Receives frames in the media VLAN for as long as it runs AVB Lite, whether or not it is listening to a stream, adding the media VLAN to its interface's VLAN filter or turning the filter off where needed, and with media VLAN 0 also accepts untagged media frames | M | [§7](#7-forwarding--qos) |

A baseline network is AVB Lite conformant if every switch in the media path behaves as [Baseline networks](#baseline-networks-unmanaged-switches) assumes. An enhanced network is AVB Lite conformant if every switch in the media path is configured as [Enhanced networks](#enhanced-networks-managed-switch-configuration) specifies.
