# AV Calling Profile

This profile is for calls between two computers on the same network, with sound and pictures or with sound alone. It specifies the streams of a call, how the two sides keep sound and pictures in step, and a protocol for finding who can be called, ringing them, and ending the call.

Version: 1.0-draft

---

## 1. Scope

A call on an AVB network needs no server. Each side sends its microphone and its camera as ordinary streams, the network reserves their bandwidth, and both sides stamp what they capture with the same clock, so that each can play the other's sound and pictures in step and with a known, short delay.

This profile specifies what the two sides add to their ordinary streams:

- **Streams:** a sound stream and a picture stream in each direction, apart from the streams that the computer uses for other purposes (§2).
- **Timing:** presentation times at a stated delay from capture, and how a receiver lines up sound and pictures (§2.4).
- **A vendor-unique protocol:** IEEE 1722.1 AECP messages that say who can be called, ring a callee, exchange the streams of each side, and end the call (§3).
- **Procedure:** the order of a call, its timers, what protects a person from being seen or heard before they answer, calls with sound alone, calls that are answered without a person, and calls in which the callee sees and hears the caller before answering (§4).

How an application shows a call, how it chooses a camera or a microphone, and how it codes pictures are out of scope.

### 1.1 Roles

- **Call endpoint:** a computer that can take part in a call. It has an ATDECC entity with the stream outputs and inputs of §2, and an ATDECC controller that sends and answers the messages of §3.
- **Call entity:** the entity of a call endpoint that answers CALL_PROBE and CALL_RING. It answers them whether or not the call application is running, so that a ring can start the application.
- **Caller** and **callee:** the call endpoint that starts a call, and the one that it rings.

A call has two sides. Calls among more than two are not specified.

### 1.2 Relation to Other Profiles

The sound streams of a call meet the Basic Audio Profile, and the picture streams meet the Basic Video Profile, with the choices of §2. The AVB Core Profile applies to a call endpoint, and its rule that a talker starts sending when it registers a Listener Ready (AVB Core Profile, §4.2) is what a call relies on to start its streams. The AVB Lite Profile and the AVB Wireless Profile apply to a call endpoint that uses them.

The vendor-unique messages of §3 follow the pattern of the Voice Assistant protocol (Voice Assistant Profile, §4) and use the same MA-S.

This profile adds stream outputs and inputs of standard formats and a vendor-unique protocol. A controller that does not know them either ignores them or displays them like any other, and they change nothing that other AVB specifications require of an entity.

### 1.3 Draft Notes (informative)

The following notes apply to this draft:

- **Protocol identifier.** The identifier of §3.1, sub-protocol `0x009`, is new. Existing implementations use `0x0CA` and have to change, and versions before and after the change cannot call each other. The identifier also has to be entered in the registry.
- **Pictures in existing implementations.** §2.3 requires the Basic Video Profile in full. Existing call implementations do not meet it yet: some offer H.264 alone on their picture output, or MJPEG without 720p, and they send H.264 in the Main or High profile, including a camera's own stream passed through unchanged. None sends or accepts raw video, none has the video descriptors that state `path_latency`, and they set a picture's presentation time to its capture time plus the maximum transit time, which §2.4 does not allow.
- **Sound format.** §2.2 follows the Basic Audio Profile: 24-bit samples in 32-bit integers. Existing implementations list a `bit_depth` of 32 first, and so send that today.
- **Protocol version 3.** The fields for calls with sound alone (§4.4), for calls answered without a person (§4.5) and for Class A (§4.6), and the message and flags of call preview (§4.8), are proposals. No implementation sends them yet.
- **Security.** AECP has no authentication: a caller's controller entity ID and name are whatever its messages say. A list of permitted callers is therefore advisory only. Streams are not encrypted, so anyone with a controller on the network can bind to a call's streams.
- **Not specified in this draft:** changing between sound alone and pictures during a call, echo cancellation, calls among more than two, and screen sharing.

---

## 2. Streams

### 2.1 Call Streams

A call endpoint's entity shall have, for calls:

- a sound STREAM_OUTPUT and a sound STREAM_INPUT;
- a picture STREAM_OUTPUT and a picture STREAM_INPUT, if it sends or shows pictures. Pictures are optional: an endpoint without them takes calls with sound alone (§4.4).

The sound streams of a call shall be separate from the entity's other sound streams. A computer's main output often feeds a mixer or loudspeakers through a standing connection, and a call must not disturb it.

A side states which of its outputs carry its call, and their formats, in the streams it sends during the call's set-up (§3.6). A side that has no picture output states none. A side states its picture output whether its camera is on or off (§2.5).

### 2.2 Sound

A call's sound streams shall meet the Basic Audio Profile, with these choices:

| Parameter | Value |
|-----------|-------|
| Format | AAF, 48 kHz, as the Basic Audio Profile specifies |
| Channels | 2-channel stream |
| SR class | B, with 12 samples per frame; or A, with 6 samples per frame, where both sides support it (§4.6) |
| Maximum transit time | 12 ms in Class B, 2 ms in Class A |

A side with one microphone shall send the same signal on both channels.

Every call endpoint shall support Class B for each of its call streams, so any two call endpoints can call each other. Class A is optional, and may be used for the sound stream, the picture stream, or both.

Some operating systems do not deliver Class A frames to applications; an endpoint on such a system takes every call in Class B (informative).

### 2.3 Pictures

A call's picture streams shall meet the Basic Video Profile, with these choices:

| Parameter | Value |
|-----------|-------|
| Format | Raw video, MJPEG or H.264, as the Basic Video Profile specifies them |
| SR class | B, or A where both sides support it (§4.6) |
| Reservation | For MJPEG and H.264, at most one AVTPDU of up to 1500 octets per class measurement interval. For raw video, that of the Basic Video Profile |
| Maximum transit time | 50 ms in Class B, 2 ms in Class A |

A call endpoint that sends or shows pictures shall meet the Basic Video Profile in full, with no exception for calls. Its picture output offers MJPEG and raw video and its picture input accepts both, so any two such endpoints share a picture format. H.264 is optional in a call, and where it is used it is in the Constrained Baseline profile at level 4.0 or lower. These limits apply to the streams of a call and do not reduce what the Basic Video Profile requires of the endpoint: a talker meets a larger compressed picture size that the profile requires of its port in MJPEG, or in H.264 outside a call. A side whose camera sends H.264 in another profile or at a higher level does not pass that stream through: it codes the pictures again, or sends MJPEG.

In Class A, an MJPEG or H.264 picture stream may reserve up to 1500 octets every 125 µs, about 96 Mb/s, so Class A pictures suit links faster than 100 Mb/s (informative).

A talker that codes H.264 itself should send no B pictures and shall send an IDR picture at least once a second, so that a listener that joins or loses an AVTPDU shows a picture again within a second.

### 2.4 Timing and Lip Sync

Both sides follow the same gPTP time, so each can state exactly when it captured a sample or a picture.

- A talker shall set the presentation times of its sound as the Basic Audio Profile specifies and of its pictures as the Basic Video Profile specifies. Each has a constant delay from capture, and for MJPEG and H.264 that delay includes the time to encode and send a frame.
- A talker shall state that delay in the `path_latency` of the AUDIO_CLUSTER of its sound output and of the VIDEO_CLUSTER of its picture output, as those profiles specify. The capture time of a sample or a picture is then its presentation time, less the stream's maximum transit time (§2.2, §2.3), less `path_latency`.
- The capture time of a sample is the time at which it was sampled. The capture time of a picture is the time at which the camera took the frame, not the time at which the frame reached the application or left the encoder.
- A listener shall read the `path_latency` of the clusters of the outputs it binds to, before it plays the call's streams.
- A listener shall play sound and show pictures so that both leave it the same time after they were captured. With *A* the time from a sample's presentation time to its sound, *V* the time from a picture's presentation time to its appearance on the display, *Ts* and *Tp* the maximum transit times of the sound stream and the picture stream, and *Ls* and *Lp* the `path_latency` of the talker's sound and picture clusters, the listener uses the delay *D* = max(*Ts* + *Ls* + *A*, *Tp* + *Lp* + *V*), and holds back whichever of the two would be early, so that both are played *D* after capture.

A listener may measure *A* once the sound's playout has settled, a few seconds into the call, and may take *V* as one frame of its display. A camera that delivers a picture later than the delay its talker states makes the pictures late, and the listener then lines up at a correspondingly later *D* (informative).

### 2.5 Mute and Camera Off

- **Mute.** A side that mutes its microphone shall keep its sound stream running and shall send silence, so that the other side's stream does not stop and restart.
- **Camera off.** A side that turns its camera off shall stop sending pictures and sends no message about it. The binding and the reservation of the picture stream shall remain, so that pictures resume at once when the camera is turned on again. A listener that is bound to a picture stream and has received no picture for 1 s shall show that the other side's camera is off. This does not apply to a call with sound alone (§4.4), in which no picture stream is bound.

---

## 3. Call Protocol

### 3.1 Protocol Identifier

The messages of this section are IEEE 1722.1 AECP `VENDOR_UNIQUE_COMMAND` and `VENDOR_UNIQUE_RESPONSE` PDUs (IEEE 1722.1-2021 §9.6). They use the MA-S of the AVB Lite Profile, with the sub-protocol identifier `0x009`:

| Bits  | Field | Value |
|-------|-------|-------|
| 47 to 12 | MA-S OUI | `0x8C1F6436C` |
| 11 to 0  | Sub-protocol identifier | `0x009` |

On the wire, this identifier is encoded as the 6 bytes `8C 1F 64 36 C0 09`.

### 3.2 Common Fields, Versions, Status and Timing

After `protocol_id`, every command and every response shall start with the same fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 0 | 2 | `u` (bit 15), `message_type` (bits 14 to 0) | `u` is 0; `message_type` takes the values below |
| 2 | 2 | `protocol_version` | The protocol version of the sender: 2, or 3 with the proposals of §4.4 to §4.6 and §4.8 |
| 4 | 8 | `call_id` | A random number that the caller chooses for the call; 0 in CALL_PROBE |

| `message_type` | Name | From | To | Section |
|----------------|------|------|----|---------|
| `0x0001` | CALL_PROBE | Any controller | A call entity | §3.4 |
| `0x0002` | CALL_RING | Caller | The callee's call entity | §3.5 |
| `0x0003` | CALL_RINGING | Callee's application | Caller | §3.6 |
| `0x0004` | CALL_ACCEPT | Callee's application | Caller | §3.6 |
| `0x0005` | CALL_DECLINE | Callee's application | Caller | §3.7 |
| `0x0006` | CALL_BUSY | Callee's application | Caller | §3.7 |
| `0x0007` | CALL_CANCEL | Caller, or either side | The other side | §3.7 |
| `0x0008` | CALL_HANG_UP | Either side | The other side | §3.7 |
| `0x0009` | CALL_ALIVE | Each side | The other side | §3.7 |
| `0x000A` | CALL_PREVIEW (protocol version 3) | Callee's application | Caller | §4.8 |

A response shall repeat the command's `message_type` and `call_id`, and shall carry the version of the side that sends the response.

**Versions.** The `protocol_version` field counts changes to the messages, and is separate from the version of this profile, which is given under the title. Version 1 has the messages above without the streams of §3.6. Version 2 adds those streams. Version 3 adds the fields of §4.4 to §4.6, and CALL_PREVIEW and its flags (§4.8). A receiver shall accept any version from 1, and shall ignore fields after those it knows, so a later version only adds fields at the end of a message. A version of 0 is invalid. Version 1 carries no streams, so a call with a protocol version 1 peer has no sound or pictures from it.

**Status.** A response's `status` takes the values of IEEE 1722.1-2021 Table 7-141, under the same names. The values used are: SUCCESS; NOT_IMPLEMENTED when the receiver takes no calls or does not know the `message_type`; BAD_ARGUMENTS when a field is short or out of range, or the version is 0; NO_RESOURCES when the receiver has been rung too often (§4.3); and NOT_SUPPORTED when a caller is asked for a preview that it does not permit (§4.8). A response with a status other than SUCCESS shall carry only the common fields, except that a BAD_ARGUMENTS response to a command whose common fields cannot be read repeats the command's payload unchanged.

**Timing.** A side that receives no response to a command within 0.5 s shall send the command again, up to three times in all.

**Names.** A name shall be carried as one octet of length followed by that many octets of UTF-8, at most 64, with no control characters.

### 3.3 Who Answers, and Addressing

The call entity shall answer CALL_PROBE and CALL_RING itself. The controllers of the two call applications send and answer every other message between them. The call entity can therefore answer while the call application is not running, and start it when a ring arrives.

- CALL_PROBE and CALL_RING shall be addressed to the call entity's entity ID. A controller that receives either shall answer NOT_IMPLEMENTED.
- Every later command shall be addressed to the other side's controller: its `target_entity_id` is the `controller_entity_id` of the other side's messages, and it is sent to the MAC address that those messages came from.
- When a ring arrives, the callee's call entity gives the call application the caller's controller entity ID, MAC address, `call_id` and name. The caller learns the callee's controller from the `controller_entity_id` of CALL_RINGING, or of CALL_ACCEPT if that arrives first.
- Until CALL_RINGING arrives, the caller knows no controller on the callee's side. A caller that abandons the call before then shall send nothing. If CALL_RINGING arrives afterwards, the caller answers it and sends CALL_CANCEL (§3.7).

### 3.4 CALL_PROBE

CALL_PROBE asks an entity whether it takes calls. The command carries only the common fields. The response continues with the following fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 12 | 1 | `flags` | Bit 0 TAKES_CALLS: the computer takes calls. Bit 1 APP_OPEN: its call application is running, so a ring is shown at once. Bit 2 PICTURES (protocol version 3): it can send or show pictures in a call. Bit 3 AUTO_ANSWER (protocol version 3): it answers calls without a person (§4.5). Bit 4 CLASS_A (protocol version 3): it can send and receive its call streams in Class A (§4.6). Bit 5 PREVIEW (protocol version 3): it supports call preview (§4.8). Other bits shall be zero |
| 13 | 1 + *n* | `name` | The name that the computer shows to callers |

An entity that takes no calls answers NOT_IMPLEMENTED to every message of this protocol. A caller shall also treat an entity that has not answered after three attempts as one that takes no calls. An entity whose own name is not a valid name (§3.2) shall answer with an empty name.

### 3.5 CALL_RING

CALL_RING starts a call. The caller shall send it to the callee's call entity, with a new `call_id`. The command continues with the following field:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 12 | 1 + *n* | `name` | The caller's name |

From protocol version 3, a `ring_flags` octet follows the name (§4.4, §4.8).

The response carries only the common fields. SUCCESS means that the call entity has taken the ring, not that a person has seen it; the callee's application reports that with CALL_RINGING. A call entity that receives CALL_RING again from the same controller with the same `call_id` within 30 s shall answer SUCCESS and shall not ring again, so a CALL_RING that is sent again because its response was lost does no harm.

### 3.6 CALL_RINGING, CALL_ACCEPT and the Streams of Each Side

- **CALL_RINGING.** The callee's application shall send CALL_RINGING to the caller when it shows the call. The caller's response shall carry the caller's streams.
- **CALL_ACCEPT.** The callee's application shall send CALL_ACCEPT when the person answers. The command shall carry the callee's streams.

A side's streams follow the common fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 12 | 8 | `entity_id` | The entity that has the side's call outputs |
| 20 | 2 | `picture_output_index` | The index of the picture STREAM_OUTPUT, or `0xFFFF` if there is none |
| 22 | 8 | `picture_format` | The current stream format of that output, or 0 |
| 30 | 2 | `sound_output_index` | The index of the sound STREAM_OUTPUT, or `0xFFFF` if there is none |
| 32 | 8 | `sound_format` | The current stream format of that output, or 0 |

From protocol version 3, a `stream_classes` octet follows these fields (§4.6), and in CALL_ACCEPT an `accept_flags` octet follows that (§4.5).

Each side thus learns the other's outputs and their formats without enumerating the other's entity, and the caller's streams reach the callee before the callee accepts.

### 3.7 Ending and Keeping a Call

- **CALL_DECLINE.** A callee that refuses the call shall send CALL_DECLINE. From protocol version 3, a `reason` octet follows the common fields in CALL_DECLINE and in CALL_HANG_UP: 0 for no reason given, and 1, NO_MATCHING_FORMAT, where the two sides cannot match a stream's format even in Class B (§4.6).
- **CALL_BUSY.** A callee's application that refuses the call because it is in another call shall send CALL_BUSY instead. A call entity that refuses a ring itself answers CALL_RING with NO_RESOURCES instead (§4.3), and a caller may show both as busy.
- **CALL_CANCEL.** A caller that abandons the call before it is answered shall send CALL_CANCEL, unless no CALL_RINGING has arrived (§3.3). Either side also sends CALL_CANCEL in answer to a message about a call that it does not know or that has ended: a side that receives CALL_RINGING, CALL_ACCEPT or CALL_ALIVE for such a call shall answer SUCCESS and then send CALL_CANCEL. Without this, a side that had ended a call in silence would keep the other side in it by answering its CALL_ALIVE.
- **CALL_HANG_UP.** A side that ends an answered call shall send CALL_HANG_UP.
- **CALL_ALIVE.** Each side shall send CALL_ALIVE every 2 s until the call ends: the callee from the time it sends CALL_RINGING, and the caller from the time it receives CALL_RINGING.

Apart from that `reason`, these messages carry only the common fields.

---

## 4. Procedure

### 4.1 Order of a Call

1. The caller finds who takes calls (§4.7), and may send CALL_PROBE to an entity, as §4.7 allows, to learn its flags and name.
2. The caller sends CALL_RING to the callee's call entity.
3. The callee's call entity shall start the call application if it is not running, and gives it the caller's controller entity ID, MAC address, `call_id` and name. The application shows the call and sends CALL_RINGING; the caller answers with its streams.
4. The person answers, and the callee sends CALL_ACCEPT with its streams.
5. Each side binds its own stream inputs to the other side's outputs (§4.2), and the streams start.
6. Either side sends CALL_HANG_UP, and each side unbinds its inputs.

**Timers.**

| Timer | Counted from | Time | When it ends |
|-------|--------------|------|--------------|
| Unreachable | The caller's CALL_RING | 20 s | If no CALL_RINGING has arrived, the caller shall end the call as unreachable and send nothing |
| Unanswered | The caller's receipt of CALL_RINGING | 30 s | The caller shall send CALL_CANCEL and end the call as unanswered |
| Silence | The last command or response received from the other side for this call | 10 s | The side shall end the call and send nothing |

The silence timer runs for the callee from the ring, and for the caller from its receipt of CALL_RINGING, and it continues through the call.

**When a command gets no response** after three attempts (§3.2):

| Command | Result |
|---------|--------|
| CALL_RING | The caller shall end the call as unreachable |
| CALL_RINGING | The callee shall end the call |
| CALL_ACCEPT | The callee shall end the call as lost |
| CALL_PREVIEW | There is no preview, and the call shall continue to ring |
| CALL_ALIVE, CALL_CANCEL, CALL_HANG_UP | Nothing further; the silence timer covers it |

**When a response is not SUCCESS:** a caller treats NO_RESOURCES to CALL_RING as busy, and any other refusal as unavailable. A callee whose CALL_RINGING is refused shall end the call. A side whose CALL_ACCEPT or CALL_ALIVE is refused shall treat the call as lost.

### 4.2 Binding and Privacy

- A side shall send sound and pictures on its call outputs only while it has an answered call, or, as a caller, during a preview that it permitted (§4.8). At any other time its sound output sends silence and its picture output sends nothing, whoever has bound them. Binding alone does not protect a person, because any controller can bind any input to any output.
- A side whose call ends shall stop sending at once, even if the other side's inputs are still bound.
- Each side shall bind only its own stream inputs, to the outputs that the other side stated. Before it binds an input, it shall set the input's stream format to the format stated for that output. Neither side's controller shall change the other side's entity.
- A talker starts sending a call stream only when it registers a Listener Ready for it (AVB Core Profile, §4.2). A bridge discards the frames of an SR class toward a port that has no reservation, so frames sent earlier would be lost (informative).
- When a call ends for any reason, whether it is hung up, cancelled, declined or lost, each side shall unbind its inputs. A talker stops sending when its last listener has gone.

If a side disappears without unbinding, its listener registration ends through MRP, and until then the other side's talker may keep sending (informative).

### 4.3 Limits on Ringing

A call entity protects its computer and the person from being rung without end. It shall keep each new ring that it takes for 30 s, and shall treat a CALL_RING as follows:

| CALL_RING | Answer |
|-----------|--------|
| From the same controller and with the same `call_id` as a ring it keeps | SUCCESS, and it does not ring again (§3.5) |
| A new ring from a controller less than 2 s after that controller's last new ring | NO_RESOURCES |
| A new ring from any controller less than 1 s after the last new ring | NO_RESOURCES |

A caller is known only by the `controller_entity_id` in its messages, which a sender can choose freely. The limit of one new ring a second from all callers together is therefore the one that cannot be evaded (informative).

### 4.4 Calls with Sound Alone (protocol version 3, proposed)

A call may carry sound alone, because a side has no camera or display, or because a person chooses it.

- A computer that can send or show pictures in a call shall set PICTURES in its CALL_PROBE response (§3.4). A computer that does not set it takes calls with sound alone.
- A caller that wants sound alone shall set AUDIO_ONLY, bit 0 of the `ring_flags` octet that follows the name in CALL_RING. Bit 1 is PREVIEW_OK (§4.8). Other bits shall be zero.
- In a call with sound alone, neither side shall state a picture output, neither shall bind a picture input, and neither shall turn its camera on. Each side shows a call with sound alone, and not that the other side's camera is off (§2.5).
- A callee may answer a call with pictures as a call with sound alone: it states no picture output in CALL_ACCEPT and does not bind the caller's picture output.

Pictures travel only toward a side that has bound them. A callee of an earlier protocol version, which ignores AUDIO_ONLY, may state a picture output, but the caller does not bind it, so no pictures are sent (informative).

### 4.5 Auto-Answer (protocol version 3, proposed)

A callee may answer calls without a person, as an intercom or a room unit does. This is a setting of the callee, chosen by its owner, and off unless the owner turns it on.

- A computer that answers without a person shall set AUTO_ANSWER in its CALL_PROBE response (§3.4).
- The callee shall send CALL_RINGING as for any call. When it has the caller's response, with the caller's streams, it shall send CALL_ACCEPT.
- It shall set AUTO_ANSWERED, bit 0 of the `accept_flags` octet that follows the streams and `stream_classes` in CALL_ACCEPT, so that the caller can show that the call was answered without a person. Other bits shall be zero.
- For as long as an auto-answered call lasts, the callee shall make it known where it is, with a sound when the call starts and a visible indication throughout.

Whom a callee answers without a person, whether such a call includes its pictures, and whether it waits before it answers are settings of the callee's application, and this profile does not specify them. A callee that answers only some callers should bear in mind that a caller's identity is not authenticated (§1.3).

An endpoint that has no separate call application may let its call entity do the application's part as well, with the call entity's entity ID as both the target of CALL_RING and the controller of its later messages.

### 4.6 Matching Formats and Classes (protocol version 3, proposed)

A stream can run only if its talker and its listener use the same stream format and the same SR class. A protocol version 2 callee states its own output's format, and each side sets its input to the format stated (§4.2), without the checks of this section (informative).

- A side shall bind an input only to an output whose stated format and class that input accepts.
- An AAF stream format shows its class by its samples per frame: 6 for Class A and 12 for Class B at 48 kHz. A CVF or RVF stream format does not show its class, so the class is stated separately.
- A side shall state the classes of its streams in the `stream_classes` octet that follows its streams (§3.6): bit 0 is set if the picture stream is in Class A, and bit 1 if the sound stream is. A clear bit, or no octet, means Class B. Other bits shall be zero. For the sound stream, bit 1 shall agree with the samples per frame of its format.
- An endpoint that can send and receive its call streams in Class A shall set CLASS_A in its CALL_PROBE response (§3.4).

**Who chooses.** The caller chooses the class of each stream. It may choose Class A only if the callee's CALL_PROBE response set CLASS_A; a caller that does not know the callee's flags shall use Class B. It shall state its choice with its streams, in its response to CALL_RINGING. The callee shall use the same format and class, stream for stream, for its own outputs. For MJPEG, the same format means the same picture size; the RFC 2435 type may differ, because every listener accepts both types (Basic Video Profile). For raw video, it means the same stream format.

**Falling back to Class B.** Every call endpoint supports Class B for each of its call streams (§2.2), so the two sides can always match a stream in Class B.

- A callee that cannot receive a stream in the format or class that the caller stated, or cannot send in it, shall state that stream in Class B in its CALL_ACCEPT, in the format that every call endpoint shares: for sound, the format of §2.2, and for pictures, MJPEG at 720p, which every talker offers and every listener accepts (Basic Video Profile).
- A caller that finds, in CALL_ACCEPT, a stream stated in another format or class than its own shall change its own output for that stream to the format and class in CALL_ACCEPT, and shall do so before it answers CALL_ACCEPT, because the format of an output cannot be changed once it is running. A callee that stated a stream in another format or class than the caller's shall bind that input only after the caller has answered CALL_ACCEPT with SUCCESS. Each side binds its input in the format agreed.
- The call fails only if the two sides cannot match a stream even in Class B. The callee shall then send CALL_DECLINE with the `reason` NO_MATCHING_FORMAT (§3.7), or the caller shall send CALL_HANG_UP with that `reason`, and each side shows that the call could not be made, and not that it was declined.

**After a call preview.** A call that was previewed is answered as §4.8 specifies: the caller's outputs are already running, so the caller shall not change them, and the callee's outputs may differ from them in format and class.

### 4.7 Finding Who Takes Calls

ADP has no field in which an entity could say that it takes calls, so a caller asks each likely entity with CALL_PROBE. The following rules limit the cost of doing so:

- A call entity shall set the VENDOR_UNIQUE_SUPPORTED entity capability in its ADP advertisements.
- A caller shall send CALL_PROBE only to entities that set that capability.
- A caller may probe an entity once when ADP shows that the entity has appeared or has changed. Otherwise it shall probe only while it shows its list of people to call.
- While a caller shows that list, it may probe again from time to time, so that names and flags are current, and it shall remove an entity that ADP shows as departed or that has stopped answering.

Other entities set VENDOR_UNIQUE_SUPPORTED as well, so the capability narrows the entities to probe but does not identify call entities. A probe to an entity that takes no calls costs one exchange (informative).

### 4.8 Call Preview (protocol version 3, proposed)

In a call preview, the callee sees and hears the caller before it answers, and sends nothing back until it does. A person can thus see who is at the door or at the desk before deciding to answer. Only the caller is seen and heard early, so a preview needs the caller's permission and is shown to the caller throughout.

**Permission and request.**

- An endpoint that supports call preview, as a caller and as a callee, shall set PREVIEW in its CALL_PROBE response (§3.4).
- A caller that permits a preview of a call shall set PREVIEW_OK, bit 1 of the `ring_flags` octet in CALL_RING (§4.4). A callee shall not ask for a preview of a call whose ring did not set it.
- The callee's application asks for the preview with CALL_PREVIEW. It shall send CALL_PREVIEW after the caller has answered CALL_RINGING, so that it has the caller's streams, and before it sends CALL_ACCEPT. It shall not send CALL_ACCEPT while a CALL_PREVIEW is unanswered. The command and its response carry only the common fields.
- A caller that set PREVIEW_OK, and still permits the preview, shall answer SUCCESS. A caller that did not set it shall answer NOT_SUPPORTED, and so shall a caller that can no longer permit a preview, because the person has withdrawn the permission while the call rang or because its camera or microphone does not start. A caller of an earlier protocol version answers NOT_IMPLEMENTED. In each of these cases there is no preview and the call continues to ring.
- A caller that receives CALL_PREVIEW again for the same call shall answer as before. Once the call is answered, it shall answer SUCCESS and change nothing. A caller that receives CALL_PREVIEW for a call that it does not know, or that has ended, shall answer NOT_SUPPORTED and then send CALL_CANCEL.

**During the preview.**

- The preview lasts from the caller's SUCCESS until the call is answered or ends.
- After the caller's SUCCESS, the callee shall bind its inputs to the caller's outputs, in the formats and classes that the caller stated (§4.2, §4.6). It shall ask for a preview only if its inputs accept them, and shall bind no input that does not.
- The caller sends sound and pictures on its call outputs as in an answered call. It may mute its microphone or turn its camera off as in a call (§2.5). In a call with sound alone (§4.4), the preview carries sound alone.
- The caller shall show a clear indication, for as long as the preview lasts, that the other side can already see and hear it, or hear it in a call with sound alone. It shall show the indication before it answers SUCCESS, and shall send silence and no pictures until it has answered. Its streams reach the callee once the callee has bound them (§4.2).
- The callee shall send no sound or pictures on its call outputs, as before any answered call (§4.2). The caller binds none of its inputs, since the callee has stated no streams yet.
- The timers of §4.1 run as for any call that rings, so a preview that is not answered ends with the unanswered timer, 30 s after the caller received CALL_RINGING. A preview that is asked for late in the ring lasts only for what is left of that time (informative).

**Answering and ending.**

- When the person answers, the callee sends CALL_ACCEPT with its streams, and shall keep the inputs that it bound for the preview.
- The callee states each of its outputs in the caller's format and class if it can send in them. Otherwise it states that output in Class B, in the format that every call endpoint shares (§4.6).
- The caller's outputs are running, so their formats and classes do not change. The caller shall bind its inputs in the formats and classes that the callee stated, and shall remove the indication. After a preview, the two directions of a call may therefore differ in format and class, which §4.6 does not otherwise allow.
- If the call is declined or cancelled, or ends on a timer, the caller stops sending at once and the callee unbinds its inputs (§4.2).

Whether a caller permits previews, and which callers a callee previews, are settings of each application, and this profile does not specify them. A callee may preview some callers, answer others without a person (§4.5), and ring for the rest. A call that is answered without a person has no preview.

A preview plays a caller's sound, and shows its pictures, where the callee is, before anyone there has agreed to the call. A caller's identity is not authenticated (§1.3), so a callee should preview only callers that its owner has chosen, and with that setting off until the owner turns it on. The limits on ringing (§4.3) apply to previewed calls as to any other (informative).

---

## 5. Conformance

In the Status column, M is mandatory, R is recommended and O is optional.

| ID | Requirement | Status | Reference |
|----|-------------|--------|-----------|
| | **Call endpoint** | | |
| CALL-01 | Has a sound STREAM_OUTPUT and STREAM_INPUT for calls, apart from its other sound streams, and a picture output and input if it sends or shows pictures | M | §2.1 |
| CALL-02 | Supports Class B for every call stream | M | §2.2, §2.3 |
| CALL-59 | Supports Class A for its call streams | O | §2.2, §2.3, §4.6 |
| CALL-03 | Meets the Basic Audio Profile for its call sound, sent as a 2-channel AAF stream at 48 kHz, with a maximum transit time of 12 ms in Class B or 2 ms in Class A | M | §2.2 |
| CALL-04 | If it sends or shows pictures, meets the Basic Video Profile in full for its call pictures, with a maximum transit time of 50 ms in Class B or 2 ms in Class A | M | §2.3 |
| CALL-05 | Sets the presentation times of its sound as the Basic Audio Profile specifies and of its pictures as the Basic Video Profile specifies, and states the delay from capture in the `path_latency` of each output's cluster | M | §2.4 |
| CALL-06 | Reads the `path_latency` of the clusters of the outputs it binds to, and plays sound and shows pictures the same time after their capture | M | §2.4 |
| CALL-08 | Sends silence while muted, and stops sending pictures, keeping the binding, while its camera is off | M | §2.5 |
| CALL-09 | Starts every message with the common fields, accepts any protocol version from 1, and ignores fields it does not know | M | §3.2 |
| CALL-10 | Sends a command again after 0.5 s without a response, up to three times in all | M | §3.2 |
| CALL-11 | Sends its streams in its response to CALL_RINGING as a caller, and in CALL_ACCEPT as a callee | M | §3.6 |
| CALL-12 | Addresses CALL_PROBE and CALL_RING to the call entity, and later commands to the other side's controller | M | §3.3 |
| CALL-13 | Sends CALL_ALIVE every 2 s while a call rings and while it lasts, and ends a call after 10 s of silence | M | §3.7, §4.1 |
| CALL-14 | Keeps the timers of a call, and ends the call as they specify | M | §4.1 |
| CALL-15 | Sends sound and pictures on its call outputs only while it has an answered call, or as a caller during a preview that it permitted, whoever has bound them, and stops at once when the call ends | M | §4.2, §4.8 |
| CALL-16 | Answers CALL_RINGING, CALL_ACCEPT or CALL_ALIVE for a call it does not have with SUCCESS, then sends CALL_CANCEL | M | §3.7 |
| CALL-17 | Binds only its own inputs, in the formats that the other side stated or that §4.6 agreed, and unbinds them when the call ends for any reason | M | §4.2 |
| CALL-18 | In a call with sound alone, states and binds no picture stream (protocol version 3) | M | §4.4 |
| CALL-19 | Makes an auto-answered call known where it is for as long as it lasts, and sets AUTO_ANSWERED (protocol version 3) | M | §4.5 |
| CALL-20 | As callee, uses the caller's format and class for its own outputs, stream for stream, or falls back to Class B; binds an input only to an output whose stated format and class the input accepts; and ends the call with NO_MATCHING_FORMAT only where they cannot match even there (protocol version 3) | M | §4.6 |
| CALL-21 | Probes only entities that set VENDOR_UNIQUE_SUPPORTED: at most once when each appears or changes, and otherwise only while its list of people to call is shown | M | §4.7 |
| CALL-32 | With one microphone, sends the same signal on both channels of its sound stream | M | §2.2 |
| CALL-33 | As a listener bound to a picture stream, shows that the other side's camera is off when it has received no picture for 1 s | M | §2.5 |
| CALL-34 | In a response, repeats the command's `message_type` and `call_id`, and carries its own protocol version | M | §3.2 |
| CALL-35 | Answers a `message_type` that it does not know with NOT_IMPLEMENTED, and a field that is short or out of range, or a version of 0, with BAD_ARGUMENTS; in a response whose status is not SUCCESS, sends only the common fields | M | §3.2 |
| CALL-36 | Sends a name as one octet of length followed by that many octets of UTF-8, at most 64, with no control characters | M | §3.2 |
| CALL-37 | Answers CALL_PROBE or CALL_RING addressed to its controller with NOT_IMPLEMENTED | M | §3.3 |
| CALL-38 | As caller, sends CALL_RING with a new `call_id` for each call | M | §3.5 |
| CALL-39 | As caller, sends nothing when it abandons a call before CALL_RINGING has arrived | M | §3.3 |
| CALL-40 | Ends a call whose CALL_RING, CALL_RINGING or CALL_ACCEPT gets no response after three attempts or a response other than SUCCESS, and a call whose CALL_ALIVE is refused | M | §4.1 |
| CALL-41 | Sets the bits of `ring_flags`, `stream_classes` and `accept_flags` that this profile does not define to zero (protocol version 3) | M | §4.4, §4.5, §4.6 |
| CALL-42 | As caller, sets AUDIO_ONLY in CALL_RING for a call with sound alone (protocol version 3) | M | §4.4 |
| CALL-43 | As a callee that answers without a person, sends CALL_RINGING as for any call, and sends CALL_ACCEPT only when it has the caller's response (protocol version 3) | M | §4.5 |
| CALL-44 | States the class of each of its streams in `stream_classes`, with the sound stream's bit in agreement with the samples per frame of its format (protocol version 3) | M | §4.6 |
| CALL-45 | As caller, chooses Class A for a stream only if the callee's CALL_PROBE response set CLASS_A, and states its choice with its streams in its response to CALL_RINGING (protocol version 3) | M | §4.6 |
| CALL-46 | As caller, changes its output to the format and class that CALL_ACCEPT states for that stream before it answers CALL_ACCEPT, except after a preview; as a callee that stated another format or class than the caller's, binds that input only after the caller has answered CALL_ACCEPT with SUCCESS (protocol version 3) | M | §4.6 |
| CALL-47 | As caller, treats an entity that has not answered CALL_PROBE after three attempts as one that takes no calls, and removes from its list of people to call an entity that ADP shows as departed or that has stopped answering | M | §3.4, §4.7 |
| CALL-55 | As callee, sends CALL_RINGING when its application shows the call, and CALL_ACCEPT when the person answers | M | §3.6 |
| CALL-56 | As callee, sends CALL_DECLINE when it refuses a call, or CALL_BUSY when its application refuses because it is in another call | M | §3.7 |
| CALL-57 | As caller, sends CALL_CANCEL when it abandons a call after CALL_RINGING has arrived and before the call is answered | M | §3.7 |
| CALL-58 | Sends CALL_HANG_UP when it ends an answered call | M | §3.7 |
| | **Call entity** | | |
| CALL-22 | Sets the VENDOR_UNIQUE_SUPPORTED entity capability in ADP | M | §4.7 |
| CALL-23 | Answers CALL_PROBE with its flags and name | M | §3.4 |
| CALL-24 | Answers CALL_RING, and starts the call application if it is not running | M | §3.3, §3.5 |
| CALL-25 | Answers a repeated CALL_RING within 30 s with SUCCESS, without ringing again | M | §3.5, §4.3 |
| CALL-26 | Limits new rings to one from each controller every 2 s and one a second in all, and answers NO_RESOURCES beyond the limits | M | §4.3 |
| CALL-48 | Sets PICTURES, AUTO_ANSWER and CLASS_A in its CALL_PROBE response where each applies, and sets the other bits of `flags` to zero (protocol version 3) | M | §3.4, §4.4, §4.5, §4.6 |
| CALL-49 | Answers CALL_PROBE with an empty name if its own name is not a valid name | M | §3.4 |
| | **Call endpoint that supports call preview (protocol version 3)** | | |
| CALL-27 | Sets PREVIEW in its CALL_PROBE response | M | §4.8 |
| CALL-28 | As callee, sends CALL_PREVIEW only for a call whose ring set PREVIEW_OK, after it has the caller's streams and before CALL_ACCEPT | M | §4.8 |
| CALL-29 | As caller, answers CALL_PREVIEW with SUCCESS only if its ring set PREVIEW_OK and it still permits the preview, and with NOT_SUPPORTED otherwise | M | §4.8 |
| CALL-30 | As caller, shows for as long as a preview lasts that the other side can already see and hear it, starting before it answers CALL_PREVIEW with SUCCESS | M | §4.8 |
| CALL-31 | As callee, sends no sound or pictures on its call outputs during a preview, and keeps its bound inputs when it answers | M | §4.8 |
| CALL-50 | As caller, sets PREVIEW_OK in CALL_RING for a call of which it permits a preview | M | §4.8 |
| CALL-51 | As callee, does not send CALL_ACCEPT while a CALL_PREVIEW is unanswered, and continues to ring without a preview when CALL_PREVIEW gets a response other than SUCCESS, or none after three attempts | M | §4.1, §4.8 |
| CALL-52 | As caller, answers a repeated CALL_PREVIEW for the same call as before, or with SUCCESS and no change once the call is answered; answers CALL_PREVIEW for a call it does not have with NOT_SUPPORTED, then sends CALL_CANCEL | M | §4.8 |
| CALL-53 | As callee, binds its inputs to the caller's outputs only after the caller's SUCCESS, and asks for a preview only if its inputs accept the formats and classes that the caller stated | M | §4.8 |
| CALL-54 | As caller, when a previewed call is answered, keeps the formats and classes of its outputs, binds its inputs in those that the callee stated, and removes the indication | M | §4.6, §4.8 |
