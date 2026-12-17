# Basic Audio Profile

This tsLAN profile specifies the basic requirements for audio streaming compatibility.

Talkers and listeners of this profile shall also meet the AVB Core Profile, which specifies how they synchronize, reserve bandwidth and connect their streams.

Version: 1.0-draft

---

## 1. Stream Format

Talkers and listeners shall support the following format:

| Parameter | Value |
|-----------|-------|
| Format | AAF (AVTP Audio Format) |
| Bit depth | 24-bit samples packed in 32-bit integers, and 32-bit samples |
| Sample rate | 48 kHz |

A talker shall offer, and a listener shall accept, both bit depths in every stream size and SR class it supports. At a bit depth of 32, a talker whose source has 24 bits or fewer shall set the low 8 bits of each sample to zero, unless another profile assigns them, and a listener may discard them.

This format is the one that every device shares, and it does not exclude others. A talker may also offer, and a listener may also accept, any other format, such as another sample rate.

---

## 2. SR Class

Talkers and listeners shall support SR Class B. A device that can handle Class A's frame rate of 8000 frames per second on each of its streams shall also support SR Class A.

| SR class | Required | Frames per second | Samples per frame at 48 kHz |
|----------|----------|-------------------|-----------------------------|
| B | Always | 4000 (one every 250 µs) | 12 |
| A | If the device can handle 8000 frames per second | 8000 (one every 125 µs) | 6 |

To support Class B, a talker shall be able to send, and a listener to receive, a Class B stream of one frame every 250 µs, carrying 12 samples per channel at 48 kHz. No device is required to handle a Class B stream sent at Class A's frame rate, two 6-sample frames every 250 µs, and talkers should not send one: it takes twice as many frames, and some bridges reserve too little bandwidth for it (AVB Wireless Profile, §4).

Because every device supports Class B, any talker and any listener share at least one SR class.

Class A has lower latency: IEEE 802.1BA allows a Class A stream 2 ms across seven hops, against 50 ms for Class B. Some devices support Class A but not Class B, and a device that supports only Class B cannot connect to them (informative).

---

## 3. Channel Layout

Talkers and listeners shall carry audio in streams of the following sizes: 2 channels, then 8 channels, doubling up to the largest stream whose frames fit in one Ethernet frame. The number of channels to carry determines the stream size:

| Channels to carry | Stream size to use |
|-------------------|--------------------|
| 1 to 2 | 2-channel stream |
| 3 to 8 | 8-channel stream |
| 9 to 16 | 16-channel stream |
| 17 to 32 | 32-channel stream (Class A only) |

Each frame of a stream shall fit in one Ethernet frame, with an AVTPDU of at most 1500 octets, so a stream size is required in an SR class only if its frames fit. At 48 kHz, a Class B frame holds up to 30 channels and a Class A frame up to 61. The 32-channel stream is therefore Class A only, and no larger stream size fits in either class.

Channels shall be assigned from the lowest channel number up. Any unused channels in the stream shall be left empty.

Every talker and listener shall support both the 2-channel and the 8-channel stream in each SR class it supports, however many channels it has, so that a stereo device and an 8-channel device can always connect. A device that supports a larger stream size shall also support every smaller size in the table above. Which of its channels a device carries in a smaller stream is left to the implementer.

Support for other channel counts, such as 1, 4 or 6, is optional.

---

## 4. Latency

The capture time of a sample is the time at which it was sampled at the source, such as its conversion from an analogue signal or its arrival at a digital audio input. IEEE 1722-2016 §4.3.3 measures the presentation time of a sample from the transfer of its AVTPDU to the MAC layer, which is later than the capture time.

A talker shall keep the delay from the capture time of a sample to that transfer constant for the life of the stream. It shall state this delay, in nanoseconds, in the `path_latency` of each AUDIO_CLUSTER of its stream output port (§5).

The capture time of a sample is then its presentation time, less the stream's maximum transit time, less `path_latency` (informative).

A listener should state, in the `path_latency` of each AUDIO_CLUSTER of its stream input port, the delay from the presentation time of a sample to its output from the device.

A `path_latency` of 0 means that the delay is not stated. A talker shall therefore not state 0, and a listener that does not state its delay sets the field to 0. A device that reads 0 from the cluster of another device has no stated delay to use.

Where the signal source of a cluster is its AUDIO_UNIT, the `block_latency` of the cluster shall have the same value as its `path_latency`.

---

## 5. Discovery

A talker shall list each format it offers among the formats of its STREAM_OUTPUT descriptor, and a listener shall list each format it accepts among the formats of its STREAM_INPUT descriptor, using the PCM stream format of IEEE 1722-2016 Annex I.2.4.1:

| Field | Value |
|-------|-------|
| `format` | INT_32BIT |
| `bit_depth` | 24, and 32 in a second entry |
| `nsr` | 48 kHz |
| `channels_per_frame` | The stream size (§3) |
| `samples_per_frame` | 12 for Class B, 6 for Class A (§2) |

A stream lists each stream size at both bit depths and, where it supports both SR classes, with both values of `samples_per_frame`. A device that offers or accepts every channel count from 1 up to a stream size may list them as one entry with the `ut` bit set to 1 (Annex I.2.4). The `stream_flags` of each STREAM_OUTPUT and STREAM_INPUT shall set CLASS_B, and shall set CLASS_A where the stream supports Class A (IEEE 1722.1-2021 Table 7-9).

These requirements are a minimum. A device may list other formats, such as another sample rate or channel count.

**Entity model.** A talker and a listener shall describe their audio streams with the following descriptors of IEEE 1722.1-2021:

| Descriptor | Requirement |
|------------|-------------|
| AUDIO_UNIT (§7.2.3) | One for each clock domain of the audio streams, with 48 kHz among its sampling rates |
| STREAM_PORT_OUTPUT or STREAM_PORT_INPUT (§7.2.13) | At least one in an AUDIO_UNIT for the streams of a talker, and at least one for the streams of a listener |
| AUDIO_CLUSTER (§7.2.16) | One in the stream port for each audio channel the device sends or receives, with a `channel_count` of 1 and a `format` of MBLA (Table 7-28) |
| Mapping on a stream port input | No AUDIO_MAP. The mapping is dynamic: a controller reads it with GET_AUDIO_MAP and changes it with ADD_AUDIO_MAPPINGS and REMOVE_AUDIO_MAPPINGS |
| Mapping on a stream port output | Either AUDIO_MAP descriptors (§7.2.19), or no AUDIO_MAP and a dynamic mapping as on an input |

The `path_latency` and `block_latency` of a cluster are specified in §4.

An AUDIO_MAP shall name only a stream channel that exists in every format its stream lists, and no two mappings of a stream port output shall name the same stream channel.

A stream output that lists more than one stream size therefore either maps only the channels of its smallest size in an AUDIO_MAP, or uses a dynamic mapping (informative).

A listener shall accept a change of the mapping of a stream input at any time, including while the stream input is bound (AVB Core Profile, §4.1).

A device shall keep the sampling rate of each AUDIO_UNIT, the current format of each stream and its dynamic mappings across restarts.

**Commands.** A talker and a listener shall respond to the following commands, each as IEEE 1722.1-2021 specifies:

| Command | Target |
|---------|--------|
| GET_STREAM_FORMAT (§7.4.10) and SET_STREAM_FORMAT (§7.4.9) | Each STREAM_OUTPUT and STREAM_INPUT |
| GET_SAMPLING_RATE (§7.4.22) and SET_SAMPLING_RATE (§7.4.21) | Each AUDIO_UNIT |
| GET_AUDIO_MAP (§7.4.44), ADD_AUDIO_MAPPINGS (§7.4.45) and REMOVE_AUDIO_MAPPINGS (§7.4.46) | Each stream port that has no AUDIO_MAP |

A device shall refuse SET_STREAM_FORMAT with a status of STREAM_IS_RUNNING on a stream input that is bound or a stream output that is streaming, and with BAD_ARGUMENTS where a mapping names a stream channel that the new format does not have.

A device shall treat as invalid a mapping that names a stream channel that the current format of the stream does not have, and a command that would map two stream channels to one cluster channel of an input or two cluster channels to one stream channel of an output. It shall answer a command that contains an invalid mapping with BAD_ARGUMENTS and shall add none of its mappings. A mapping command for a stream port output that has an AUDIO_MAP shall be answered with NOT_SUPPORTED.

In a response to GET_AUDIO_MAP, `number_of_maps` shall not change with the number of mappings. Each channel belongs to one map, fixed for the configuration, and a map holds at most 176 channels.

A stream port with 176 channels or fewer therefore has one map, which may be empty (informative).

A device may also provide other means of changing a format or a mapping, such as its own controls. Whatever means is used, the descriptors and the responses to these commands shall state what is in use.

---

## 6. Conformance

In the Status column, M is mandatory, R is recommended and O is optional.

| ID | Requirement | Status | Reference |
|----|-------------|--------|-----------|
| | **Talker and listener** | | |
| BA-01 | Supports AAF at 48 kHz, and offers as a talker and accepts as a listener both 24-bit samples packed in 32-bit integers and 32-bit samples, in every stream size and SR class it supports | M | §1 |
| BA-02 | Supports SR Class B, with one frame every 250 µs that carries 12 samples per channel | M | §2 |
| BA-03 | Supports SR Class A, with one frame every 125 µs that carries 6 samples per channel, if it can handle 8000 frames per second on each of its streams | M | §2 |
| BA-04 | Supports the 2-channel stream and the 8-channel stream in each SR class it supports, however many channels it has | M | §3 |
| BA-05 | If it supports a larger stream size, supports every smaller stream size of the table | M | §3 |
| BA-06 | Keeps each frame of a stream within one Ethernet frame, with an AVTPDU of at most 1500 octets | M | §3 |
| BA-07 | Assigns channels from the lowest channel number up, and leaves unused channels empty | M | §3 |
| BA-08 | As a talker, does not send a Class B stream at Class A's frame rate, two 6-sample frames every 250 µs | R | §2 |
| BA-09 | As a talker, keeps the delay from the capture time of a sample to the transfer of its AVTPDU to the MAC layer constant, and states it in the `path_latency` of each AUDIO_CLUSTER of its stream output port, never as 0 | M | §4 |
| BA-10 | As a listener, states the delay from the presentation time of a sample to its output in the `path_latency` of each AUDIO_CLUSTER of its stream input port | R | §4 |
| BA-11 | Lists each format it offers or accepts in its STREAM_OUTPUT or STREAM_INPUT descriptor with the PCM stream format values of §5, and sets CLASS_B, and CLASS_A where it supports Class A, in the `stream_flags` | M | §5 |
| BA-12 | Describes its audio streams with an AUDIO_UNIT that lists 48 kHz, a stream port, and one AUDIO_CLUSTER for each channel with a `channel_count` of 1 and a `format` of MBLA | M | §5 |
| BA-13 | As a listener, has no AUDIO_MAP on a stream port input, and accepts a change of mapping at any time, including while the stream input is bound | M | §5 |
| BA-14 | As a talker, names in an AUDIO_MAP only a stream channel that exists in every format its stream lists, and names no stream channel twice | M | §5 |
| BA-15 | Responds to GET_STREAM_FORMAT and SET_STREAM_FORMAT for each stream, to GET_SAMPLING_RATE and SET_SAMPLING_RATE for each AUDIO_UNIT, and to GET_AUDIO_MAP, ADD_AUDIO_MAPPINGS and REMOVE_AUDIO_MAPPINGS for each stream port that has no AUDIO_MAP | M | §5 |
| BA-16 | Refuses SET_STREAM_FORMAT with STREAM_IS_RUNNING on a bound stream input or a streaming stream output, and with BAD_ARGUMENTS where a mapping names a channel that the new format does not have | M | §5 |
| BA-17 | Answers a mapping command that contains an invalid mapping with BAD_ARGUMENTS and adds none of its mappings, and answers a mapping command for a stream port output that has an AUDIO_MAP with NOT_SUPPORTED | M | §5 |
| BA-18 | Gives the same `number_of_maps` in a response to GET_AUDIO_MAP whatever the number of mappings | M | §5 |
| BA-19 | Keeps the sampling rate of each AUDIO_UNIT, the current format of each stream and its dynamic mappings across restarts | M | §5 |
