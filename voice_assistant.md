# Voice Assistant Profile

This profile is for audio endpoints that hold spoken conversations with a voice assistant on the network. It specifies how an endpoint describes what it captures, marks voice activity in its stream, reports events, accepts commands, and exposes its settings.

Version: 1.0-draft

---

## 1. Scope

A voice assistant listens to people through the microphones of endpoints in their rooms and answers through the speakers of those endpoints, in full duplex and in several rooms at once. AVB gives the assistant what a conversation needs and the open internet does not: one clock for every sample, a fixed latency in both directions, and output buffers measured in milliseconds. As a result, the assistant knows which word a person was hearing when they spoke over it, and it stops speaking within a few milliseconds of deciding to.

To support this, the profile specifies what an endpoint adds to its ordinary streams:

- **Streams:** a capture stream and a playback stream that stay bound between conversations (§2).
- **Voice activity in the stream:** voice activity, double-talk and speech probability, written into the low byte of each voice sample when a 32-bit stream format leaves room for it (§3).
- **A vendor-unique protocol:** IEEE 1722.1 AECP messages that carry the endpoint's capabilities and capture layout, its state, the events it detects, and the commands it accepts (§4).
- **Controls:** the endpoint's settings, exposed as AEM CONTROL descriptors of the standard control types of IEEE 1722.1 (§5).

How the assistant recognizes speech, how it decides when to talk, and what it says are out of scope.

### 1.1 Roles

- **Voice endpoint:** an ATDECC entity with at least one microphone and one speaker, which is the talker of its capture stream and the listener of its playback stream.
- **Assistant:** a system on the network that listens to the capture streams of one or more voice endpoints and talks into their playback streams. It runs a talker and a listener of its own, and an ATDECC controller that binds the streams and registers for the endpoints' unsolicited notifications.

Other controllers may enumerate a voice endpoint and set its controls, as they would for any other entity.

### 1.2 Relation to Other Profiles

All requirements of the AVB Core Profile apply to a voice endpoint and to the assistant. All requirements of the Basic Audio Profile apply to the streams of a voice endpoint. The AVB Lite Profile and the AVB Wireless Profile also apply to an endpoint that uses them (§6).

The vendor-unique messages of §4 follow the pattern of the AVB Lite status query (AVB Lite Profile, §2.4) and the AVB Wireless status query (AVB Wireless Profile, §5), and use the same MA-S.

This profile adds a stream format, a vendor-unique protocol and controls of standard types. A controller that does not know them either ignores them or displays them like any other, and they change nothing that other AVB specifications require of an entity.

### 1.3 Draft Notes (informative)

The following points are open in this draft:

- A second playback stream, mixed on the endpoint so that an assistant can speak over music from another talker, is reserved for a later revision (the MIX capability bit, §4.3).
- Settings that have no standard control type, such as indicator brightness, are left to the endpoint's manufacturer. Any further control types for this profile would be taken from the MA-S's control-type pool, as the playout delay's control type is (§5).

---

## 2. Streams

### 2.1 Voice Units

A voice endpoint shall offer at least one voice unit: a pair made up of one capture STREAM_OUTPUT and one playback STREAM_INPUT. GET_VOICE_CAPABILITIES (§4.3) identifies the pair, and every message of §4 identifies its voice unit by the STREAM_OUTPUT index of the capture stream.

Both streams shall meet the Basic Audio Profile: they use AAF at 48 kHz, always in Class B and also in Class A if the endpoint can handle it, in the 2-channel and 8-channel stream sizes that the Basic Audio Profile requires of every device.

### 2.2 Capture Stream

Channel 1 of the capture stream shall carry the voice that the assistant listens to. If the endpoint cancels echo or suppresses noise, this is the endpoint's processed voice; otherwise, it is the signal of the endpoint's microphone. The capture layout (§4.3) states what each channel carries, which shall be one of the following kinds:

| Kind | Value | Carries |
|------|-------|---------|
| Unused | 0 | Silence: every sample is zero |
| Voice | 1 | The voice for the assistant, after any processing that the endpoint applies. Used on channel 1 only |
| Microphone | 2 | The signal of one microphone, before echo cancellation and noise suppression; the capture layout gives the microphone's position |
| Beam | 3 | A beam formed from the endpoint's microphones |
| Played | 4 | A copy of what the endpoint played, as an echo reference (see below) |

In a 2-channel stream from an endpoint with one microphone and no played copy, channel 1 carries the voice, and channel 2 is either unused or carries the same microphone before echo cancellation and noise suppression, sample-aligned with channel 1. A microphone array uses the 8-channel stream size: the voice on channel 1 (often a beam that the array forms), then any other beams, its microphones and a played channel, as its capture layout (§4.3) states.

**Played channel.** An endpoint that sets PLAYED_COPY (§4.3) shall carry, in a played channel, every sample that it passes to its digital-to-analog converter, after everything it mixes in, so that the assistant's echo canceller has an exact reference for sound that the assistant did not send itself. The sample that the endpoint passed to its converter at the instant it captured microphone frame *f* is carried in frame *f* + `played_copy_offset` of the capture stream. The endpoint shall either keep this offset fixed while the stream runs and report it, or, if it cannot keep the offset fixed, report `0x7FFF`. COPY_BEFORE_VOLUME and COPY_EXCLUDES_LOCAL indicate what the copy leaves out.

**Format.** In addition to the Basic Audio Profile's 24-bit samples in 32-bit integers, an endpoint that sets AUX (§4.3) shall offer AAF INT_32BIT at 48 kHz with a `bit_depth` of 32 on its capture stream, in every stream size and SR class that it offers. Only this format carries the voice activity byte (§3), so an assistant that wants the byte binds the capture stream in this format.

**Timing.** As IEEE 1722 requires, the timestamp of each AVTPDU is the capture time of the sample that it refers to, plus the stream's maximum transit time. The endpoint shall report in `capture_delay_ns` (§4.3) any fixed delay between sound reaching the microphone and the instant that the endpoint uses as its capture time, such as the filter delay of an ADC. This lets the assistant align capture with playback to sample accuracy.

### 2.3 Playback Stream

The endpoint presents each playback sample at its presentation time, and the sound leaves its speaker a fixed delay after that time. The endpoint shall report this delay as `playback_delay_ns` (§4.3) and shall keep it fixed while the stream runs. Together, this delay and the capture delay let the assistant align its echo reference with what the microphone hears to within one sample, without any loopback.

A fixed delay that the endpoint adds after the presentation time, such as a margin that a listener on a wireless hop always keeps, is part of `playback_delay_ns`. The endpoint shall report in `playout_adjust_us` (§4.4) any delay that it adds or removes while it runs, such as a delay that a listener on a wireless hop may add after losses and then gradually remove over a period of minutes. This lets the assistant's echo canceller follow the change at once rather than search for it.

An assistant that talks to an endpoint with one speaker sends the same signal on both channels of a 2-channel playback stream (informative).

### 2.4 Standing Connections

On networks where MSRP propagates slowly, binding a stream can take seconds. An assistant shall therefore keep its streams with an endpoint bound between conversations, and shall silence them with the gates of SET_VOICE_STATE (§4.5) rather than unbinding them. An endpoint shall store its bindings and restore them after a restart without waiting for a controller.

---

## 3. Voice Activity in the Capture Stream

While the capture stream's current format is INT_32BIT with a `bit_depth` of 32, a voice endpoint that sets AUX (§4.3) shall write a voice activity byte into the low 8 bits of every channel 1 sample. In a stream whose `bit_depth` is 24, it shall write no such byte and shall leave the unused low 8 bits of every sample zero, as IEEE 1722-2016 §7.3.4 requires.

The voice then occupies the upper 24 bits of the sample, and the byte describes the same sample that carries it:

| Bits | Field | Value |
|------|-------|-------|
| 7 to 2 | `speech_probability` | 0 to 63: the endpoint's estimate of how likely the sample is to be speech, with 63 meaning certain. 0 if the endpoint does not set SPEECH_PROBABILITY |
| 1 | `double_talk` | 1 while the endpoint is playing and hears speech in the room. 0 if the endpoint does not set DOUBLE_TALK |
| 0 | `voice` | 1 while the endpoint detects voice activity |

- The endpoint shall write the byte after all gain and processing on channel 1, so that no later stage alters it.
- The byte shall be zero while no one is speaking.

  If a wireless hop saves airtime by leaving out zero low bytes, using an encapsulation that both ends support (AVB Wireless Profile, §3.7), it still saves that airtime during silence (informative).
- The low bytes of other channels shall remain zero unless their kind specifies otherwise.
- An assistant that uses the byte shall read it from the raw 32-bit sample, before any conversion to 32-bit floating point.

  Floating point keeps 24 significant bits, so in any sample louder than about −42 dBFS it can no longer carry the byte intact (informative).
- A listener that does not implement this profile plays the byte as audio: at most 255 units on a 2^31 full scale, which is below −138 dBFS (informative).

Only information that needs to line up with the samples travels in the stream. Discrete events are sent in VOICE_EVENT (§4.6).

---

## 4. Voice Assistant Protocol

### 4.1 Protocol Identifier

The messages of this section are IEEE 1722.1 AECP `VENDOR_UNIQUE_COMMAND` and `VENDOR_UNIQUE_RESPONSE` PDUs (IEEE 1722.1-2021 §9.6). They use the MA-S of the AVB Lite Profile, with the sub-protocol identifier `0x007`:

| Bits  | Field | Value |
|-------|-------|-------|
| 47 to 12 | MA-S OUI | `0x8C1F6436C` |
| 11 to 0  | Sub-protocol identifier | `0x007` |

On the wire, this identifier is encoded as the 6 bytes `8C 1F 64 36 C0 07`.

### 4.2 Common Fields, Status and Timing

After `protocol_id`, every command and every response starts with the same fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 0 | 2 | `u` (bit 15), `command_type` (bits 14 to 0) | `u` is 1 in an unsolicited response; `command_type` takes the values below |
| 2 | 2 | `stream_output_index` | The index of the STREAM_OUTPUT descriptor of the voice unit's capture stream (§2.1) |

| `command_type` | Name | Section |
|----------------|------|---------|
| `0x0000` | GET_VOICE_CAPABILITIES | §4.3 |
| `0x0001` | GET_VOICE_STATUS | §4.4 |
| `0x0002` | SET_VOICE_STATE | §4.5 |
| `0x0003` | VOICE_EVENT | §4.6 |

A response's `status` shall take the values of IEEE 1722.1-2021 Table 7-141, under the same names; values of 2 and above lie in the vendor-defined range of IEEE 1722.1-2021 Table 9-6. The values used are: SUCCESS; NOT_IMPLEMENTED for a `command_type` that the endpoint does not support; NO_SUCH_DESCRIPTOR for a `stream_output_index` that the entity does not have; NOT_SUPPORTED for a STREAM_OUTPUT that is not the capture stream of a voice unit; BAD_ARGUMENTS when a reserved bit is set or a value is out of range; and ENTITY_ACQUIRED or ENTITY_LOCKED for SET_VOICE_STATE when another controller has acquired or locked the entity, as for AEM SET commands. An endpoint shall set the reserved bits and the reserved fields of its responses to zero.

An endpoint shall answer every command within 240 ms, or extend that time by sending IN_PROGRESS responses every 120 ms, as IEEE 1722.1-2021 §9.3.2.6 requires for ATDECC commands.

An endpoint shall send its unsolicited responses to each controller that has registered for unsolicited notifications (IEEE 1722.1-2021 §7.4.37 REGISTER_UNSOLICITED_NOTIFICATION). An assistant shall run an ATDECC controller, and shall register for unsolicited notifications with every voice endpoint that it serves.

### 4.3 GET_VOICE_CAPABILITIES

GET_VOICE_CAPABILITIES reports what a voice unit can do and what its capture stream carries. The command carries only the common fields. The response continues with the following fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 4 | 1 | `protocol_version` | The protocol version that the endpoint implements: 1 |
| 5 | 1 | `channel_count` | The number of channels in the capture stream's current format; each channel is described by a channel entry below |
| 6 | 2 | `flags` | Bit 0 AUX: the endpoint writes the voice activity byte (§3). Bit 1 DOUBLE_TALK: the endpoint sets the byte's `double_talk` bit. Bit 2 SPEECH_PROBABILITY: the endpoint sets the byte's `speech_probability` field. Bit 3 AEC: the endpoint cancels echo before channel 1. Bit 4 NOISE_SUPPRESSION: the endpoint suppresses noise before channel 1. Bit 5 WAKE_WORD: the endpoint detects wake words. Bit 6 BUTTON: the endpoint has buttons. Bit 7 INDICATOR: the endpoint shows the indicator states of §4.5. Bit 8 PLAYED_COPY: the endpoint carries a played channel (§2.2). Bit 9 COPY_BEFORE_VOLUME: the played copy is taken before the volume control, and the assistant applies the volume to the copy itself. Bit 10 COPY_EXCLUDES_LOCAL: the copy does not include sounds that the endpoint plays of its own accord. Bit 11 LOCAL_PLAYBACK: the endpoint plays sounds of its own, on which DUCK_LOCAL and STOP_LOCAL act. Bit 12 MIX: reserved for a later revision and set to 0. Other bits are zero |
| 8 | 2 | `stream_input_index` | The index of the STREAM_INPUT descriptor of the voice unit's playback stream |
| 10 | 2 | `played_copy_offset` | Signed, in frames (§2.2); `0x7FFF` if the offset is not fixed; 0 if PLAYED_COPY is not set |
| 12 | 4 | `capture_delay_ns` | The fixed delay from sound reaching the microphone to the sample's capture time (§2.2) |
| 16 | 4 | `playback_delay_ns` | The fixed delay from a sample's presentation time to its sound leaving the speaker (§2.3) |
| 20 | 2 | `volume_control` | The index of the CONTROL descriptor for the speaker volume (§5), or `0xFFFF` if there is none |
| 22 | 2 | `mic_gain_control` | The index of the CONTROL descriptor for the microphone gain, or `0xFFFF` if there is none |
| 24 | 2 | `aec_control` | The index of the CONTROL descriptor that enables echo cancellation, or `0xFFFF` if there is none |
| 26 | 2 | `noise_suppression_control` | The index of the CONTROL descriptor that enables noise suppression, or `0xFFFF` if there is none |
| 28 | 2 | `wake_word_control` | The index of the CONTROL descriptor that enables wake word detection, or `0xFFFF` if there is none |
| 30 | 2 | `duck_control` | The index of the CONTROL descriptor for the ducking level, or `0xFFFF` if there is none |
| 32 | 8 × `channel_count` | Channel entries | One entry per capture channel, starting with channel 1 |

Each channel entry has the following layout:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 0 | 1 | `kind` | One of the kinds of §2.2: 0 unused, 1 voice, 2 microphone, 3 beam, 4 played |
| 1 | 1 | `number` | The number of the microphone or beam, counting from 0; 0 for other kinds |
| 2 | 2 | `x_mm` | Signed. The microphone's position in millimetres from the endpoint's reference point, positive toward the endpoint's front; 0 for other kinds |
| 4 | 2 | `y_mm` | Signed, positive toward the endpoint's left |
| 6 | 2 | `z_mm` | Signed, positive upward |

The `protocol_version` field is the version of the protocol of this section. It counts changes to the messages, and is separate from the version of this profile, which is given under the title.

The capabilities of an endpoint with eight channels take 96 octets, well within the 508 octets of a vendor-unique payload. An endpoint shall send this response unsolicited whenever its content changes, for example when a change to the capture stream's format changes the channel count. The capabilities are not configured and are therefore not persisted.

### 4.4 GET_VOICE_STATUS

GET_VOICE_STATUS reports the state of a voice unit. The command carries only the common fields. The response continues with the following fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 4 | 1 | `state_flags` | Bits 0 to 3: as SET_VOICE_STATE last set them (§4.5). Bit 4 LOCAL_PLAYING: the endpoint is playing a sound of its own. Bit 5 MIC_MUTED: a switch or setting on the endpoint has turned its microphones off. Bit 6 CAPTURE_RUNNING: the capture stream is being sent. Bit 7 PLAYBACK_RUNNING: the playback stream is being received |
| 5 | 1 | `indicator` | The indicator state that was last set (§4.5) |
| 6 | 1 | `erle_db` | Signed: the echo return loss enhancement, in dB, that the endpoint's echo canceller currently achieves; −128 if unknown or without AEC |
| 7 | 1 | reserved | 0 |
| 8 | 2 | `last_event_sequence` | The `event_sequence` of the latest VOICE_EVENT (§4.6), or 0 before the first event |
| 10 | 2 | reserved | 0 |
| 12 | 4 | `playout_adjust_us` | Signed: how many microseconds later than its presentation time plus `playback_delay_ns` (§2.3) the endpoint currently presents playback; 0 while it presents on time |

An endpoint shall send this response unsolicited whenever any field other than `erle_db` and `playout_adjust_us` changes, and whenever `playout_adjust_us` has moved by 1 ms or more from the value it last sent. Controllers that track `erle_db` shall poll it no more often than once a second.

### 4.5 SET_VOICE_STATE

SET_VOICE_STATE carries the assistant's commands to a voice unit. While a gate is set, the endpoint shall send silence in the capture stream or play silence instead of the playback stream, and shall keep the stream bound and its reservation in place. An endpoint that sets LOCAL_PLAYBACK (§4.3) shall act on DUCK_LOCAL and STOP_LOCAL, and an endpoint that sets INDICATOR shall show the indicator state that the command sets. Both the command and the response carry the following fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 4 | 1 | `state_flags` | Bit 0 GATE_CAPTURE: send silence in the capture stream, keeping its binding and reservation. Bit 1 GATE_PLAYBACK: play silence instead of the playback stream, keeping its binding and reservation. Bit 2 DUCK_LOCAL: lower the endpoint's own sounds by the ducking level (§5). Bit 3 STOP_LOCAL: stop the endpoint's own sounds. Other bits are zero |
| 5 | 1 | `indicator` | What the endpoint shows: 0 idle, 1 listening, 2 thinking, 3 speaking, 4 muted, 5 attention. Other values are reserved |
| 6 | 2 | reserved | 0 |

- The response shall carry the state that results from the command.
- An endpoint should act on the command within 5 ms of receiving it, and should apply its gates at a block boundary.
- An endpoint that lacks INDICATOR or LOCAL_PLAYBACK shall accept the fields that it cannot act on and shall report them with the values that the command set.
- The state shall not persist: after a restart, both gates are open, nothing is ducked, and the indicator is idle.
- The endpoint shall report a change of state with an unsolicited GET_VOICE_STATUS response.

A gate silences a room without unbinding its streams (§2.4), and conveys a person's request for privacy to the endpoint as well as to the assistant (informative).

### 4.6 VOICE_EVENT

VOICE_EVENT reports what the endpoint detects, timestamped on the network's clock. The endpoint shall send each event as an unsolicited response, with an `event_sequence` one more than that of the previous event and an `event_time` on the PTP timescale that it follows. A command from a controller carries only the common fields and returns the latest event, or `event_type` 0 if there has been no event yet. The response carries the following fields:

| Offset | Length | Field | Value |
|--------|--------|-------|-------|
| 4 | 2 | `event_sequence` | One more than the previous event's `event_sequence`, starting at 1 and wrapping from `0xFFFF` to 1 |
| 6 | 1 | `event_type` | 0 none, 1 WAKE_WORD, 2 BUTTON_DOWN, 3 BUTTON_UP, 4 LOCAL_PLAYBACK_START, 5 LOCAL_PLAYBACK_STOP, 6 MIC_MUTED, 7 MIC_UNMUTED. Other values are reserved |
| 7 | 1 | `event_detail` | The number of the wake word or button, counting from 0; 0 for other types |
| 8 | 8 | `event_time` | When the event happened, in nanoseconds on the PTP timescale that the endpoint follows (IEEE 802.1AS, or the AVB Lite PTP profile); for a wake word, the time at which it ended |
| 16 | 4 | `event_span_ns` | For an event that lasts some time, such as a wake word, how long before `event_time` it began; 0 otherwise |
| 20 | 4 | reserved | 0 |

- An endpoint should send an event within 10 ms of detecting it.
- Unsolicited responses are not acknowledged. An endpoint may send an event again with the same `event_sequence`, and receivers shall drop the repeats. A gap in `event_sequence` tells the assistant that it has missed an event.
- `event_time` is a capture time, so the samples that a wake word spans are presented starting at `event_time` − `event_span_ns` + the stream's maximum transit time (informative).

---

## 5. Controls

A voice endpoint shall expose its settings as AEM CONTROL descriptors (IEEE 1722.1-2021 §7.2.22) of the standard control types of IEEE 1722.1-2021 Table 7-98. These controls are set and read with SET_CONTROL and GET_CONTROL (IEEE 1722.1-2021 §7.4.25 and §7.4.26), and the endpoint shall send an unsolicited notification whenever one of them changes. GET_VOICE_CAPABILITIES (§4.3) identifies each control by its descriptor index, so that the assistant finds the controls without reading their names:

| Setting | Control type | Value |
|---------|--------------|-------|
| Speaker volume | GAIN `0x90E0F00000000004` | In dB, a level unit of IEEE 1722.1-2021 §7.3.4.23 that §7.3.5.5 allows; on the playback path |
| Microphone gain | GAIN | In dB, on the capture path |
| Echo cancellation | ENABLE `0x90E0F00000000000` | LINEAR_UINT8: 0 off, 255 on (IEEE 1722.1-2021 §7.3.5.1) |
| Noise suppression | ENABLE | 0 off, 255 on |
| Wake word detection | ENABLE | 0 off, 255 on |
| Ducking level | GAIN | In dB, 0 or less: how much DUCK_LOCAL lowers the endpoint's own sounds |

An endpoint shall give each control a name in its descriptor so that other controllers can display it clearly, and it shall keep its settings across restarts. A control that changes the level of channel 1 also changes what the assistant hears; the voice activity byte is written after such a control takes effect (§3).

**Playout delay.** A voice endpoint may also report the delay of its playback stream as a read-only CONTROL of a control type defined by this profile, taken from the control-type pool of the AVB Lite Profile's MA-S:

| Field | Value |
|-------|-------|
| `control_type` | `0x8C1F6436C1000001`, on the wire `8C 1F 64 36 C1 00 00 01` |
| `control_value_type` | CONTROL_LINEAR_INT32, read-only |
| Unit | SECONDS with a multiplier of −6, that is, microseconds |
| `signal_type`, `signal_index` | STREAM_INPUT, and the index of the voice unit's playback stream |

The control's value is how long after its presentation time a playback sample reaches the endpoint's analog output. It covers every fixed and running delay that the endpoint adds, including its codec's output delay. This is `playback_delay_ns` and `playout_adjust_us` (§4.3, §4.4) combined, except that it is measured to the analog output rather than to the speaker. The endpoint shall send an unsolicited notification at once when the value changes in a single step of 5 ms or more, and at most once a second when the value has drifted by 1 ms or more since the last notification.

An assistant can align its echo canceller from this control alone, without the messages of §4 (informative).

---

## 6. Wireless Endpoints

A voice endpoint on an 802.11 hop shall meet the AVB Wireless Profile, and its streams run in Class B, the hop's primary SR class (AVB Wireless Profile, §3.6 and §4).

- The messages of §4 cross the hop like any other AECP traffic. Over the hop, an endpoint may send each event a second time (§4.6), and controllers poll no more often than §4.4 allows.
- Because the voice activity byte is zero during silence (§3), it uses airtime only while someone is speaking (informative).
- A wireless hop adds its own transit time to both streams; the assistant obtains this time from the streams' presentation offsets and accounts for it in its timing (informative).

---

## 7. Conformance

In the Status column, M is mandatory, R is recommended and O is optional.

| ID | Requirement | Status | Reference |
|----|-------------|--------|-----------|
| | **Voice endpoint** | | |
| VA-01 | Offers a voice unit: a capture STREAM_OUTPUT and a playback STREAM_INPUT that meet the Basic Audio Profile | M | §2.1 |
| VA-02 | Carries the voice on capture channel 1, and carries every capture channel as one of the kinds of §2.2 | M | §2.2 |
| VA-03 | If it sets AUX, offers INT_32BIT with a `bit_depth` of 32 on its capture stream | M | §2.2 |
| VA-04 | If it sets PLAYED_COPY, carries what it passes to its DAC in a played channel, at a fixed offset that it reports, or reports the offset as not fixed | M | §2.2 |
| VA-05 | Reports its fixed capture and playback delays, and keeps them fixed while its streams run | M | §2.2, §2.3 |
| VA-06 | Presents playback at its presentation time, or reports in `playout_adjust_us` how much later it presents playback | M | §2.3, §4.4 |
| VA-07 | If it sets AUX, writes the voice activity byte after all gain and only at a `bit_depth` of 32, and leaves the other low bytes zero | M | §3 |
| VA-08 | Leaves unused sample bits zero at a `bit_depth` of 24 | M | §3 |
| VA-09 | Answers GET_VOICE_CAPABILITIES, GET_VOICE_STATUS, SET_VOICE_STATE and VOICE_EVENT within 240 ms, with the status codes of §4.2 | M | §4.2 to §4.6 |
| VA-10 | Sends GET_VOICE_CAPABILITIES and GET_VOICE_STATUS responses unsolicited when their content changes, and each event as it happens, to registered controllers | M | §4.3 to §4.6 |
| VA-11 | Gates its streams without unbinding them, and keeps no gate across a restart | M | §4.5 |
| VA-12 | Exposes its settings as CONTROL descriptors of standard types, identifies them in its capabilities, and sends unsolicited notifications when they change | M | §5 |
| VA-13 | If it offers the playout delay control, reports the delay read-only, in microseconds, with the notifications of §5 | M | §5 |
| VA-14 | On a wireless hop, meets the AVB Wireless Profile | M | §6 |
| VA-19 | If it sets AUX, sets the byte's `double_talk` bit and `speech_probability` field only if it sets DOUBLE_TALK and SPEECH_PROBABILITY, and writes a byte of zero while no one is speaking | M | §3 |
| VA-20 | Sets the MIX bit, the other reserved bits and the reserved fields of its responses to zero | M | §4.2 to §4.6 |
| VA-21 | If it sets LOCAL_PLAYBACK, lowers its own sounds by the ducking level on DUCK_LOCAL and stops them on STOP_LOCAL; if it sets INDICATOR, shows the indicator state that the command sets | M | §4.5 |
| VA-22 | Returns in the SET_VOICE_STATE response the state that results from the command; if it lacks INDICATOR or LOCAL_PLAYBACK, accepts the fields that it cannot act on and reports them with the values that the command set | M | §4.5 |
| VA-23 | Acts on SET_VOICE_STATE within 5 ms of receiving it, and applies its gates at a block boundary | R | §4.5 |
| VA-24 | Gives each event an `event_sequence` one more than that of the previous event, starting at 1 and wrapping from `0xFFFF` to 1, and an `event_time` on the PTP timescale that it follows; sends an event again only with the same `event_sequence` | M | §4.6 |
| VA-25 | Sends an event within 10 ms of detecting it | R | §4.6 |
| VA-26 | Names each control in its descriptor, and keeps its settings across restarts | M | §5 |
| | **Assistant** | | |
| VA-15 | Runs an ATDECC controller and registers for unsolicited notifications with each voice endpoint it serves | M | §4.2 |
| VA-16 | Keeps its streams with an endpoint bound between conversations, and silences them with gates | M | §2.4 |
| VA-17 | If it uses the voice activity byte, reads it from the raw 32-bit sample | M | §3 |
| VA-18 | Polls `erle_db` no more often than once a second | M | §4.4 |
| VA-27 | Drops a repeated event, one that has the `event_sequence` of an event it has already received | M | §4.6 |
