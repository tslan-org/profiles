# Basic Video Profile

This tsLAN profile specifies the basic requirements for video streaming compatibility: video without content protection, up to 1080p at 30 frames per second. Picture sizes and frame rates beyond those it requires are optional.

Talkers and listeners of this profile shall also meet the AVB Core Profile, which specifies how they synchronize, reserve bandwidth and connect their streams.

Version: 1.0-draft

---

## 1. Stream Formats

Every talker and listener shall support MJPEG, so any talker and any listener share at least one format. H.264 is optional: talkers should offer it in addition to MJPEG, and listeners may accept it.

| Format | Talkers | Listeners |
|--------|---------|-----------|
| MJPEG | Shall offer | Shall accept |
| H.264 | Should offer | May accept |

In both formats, video shall be progressive and without content protection. A talker shall offer each picture size it is required to offer (§2) at a frame rate of 30 frames per second or below, and a listener shall accept every frame rate up to 30 frames per second.

These requirements are a minimum, and a requirement to offer or accept one format does not exclude another. A talker may offer, and a listener may accept, any other picture size and any higher frame rate (§2). A listener lists each optional format it accepts (§5). It shall ignore a stream in a format, picture size or frame rate that it does not list, and shall continue to operate. A controller should connect a talker only to a listener that lists the format the talker sends.

MJPEG is the easier format for a listener to decode, while H.264 needs a fraction of MJPEG's bandwidth, so a talker that offers both lets each listener choose (informative).

### 1.1 MJPEG

| Parameter | Value |
|-----------|-------|
| Format | CVF (Compressed Video Format, IEEE 1722-2016 Clause 8), `format_subtype` MJPEG |
| Payload | JPEG as carried by RFC 2435: baseline sequential DCT with the standard Huffman tables |
| Sampling | Type 0 (4:2:2) or type 1 (4:2:0), RFC 2435 §4.1 |

A talker may send either type, and listeners shall accept both. Types 64 and 65, which are types 0 and 1 with restart markers, are optional.

Talkers shall include the quantization tables in the first AVTPDU of every frame, with a Q value from 128 to 255 and a non-zero Length (RFC 2435 §3.1.8 and §4.2), so that a listener can decode the first complete frame it receives. Listeners shall also accept a Q value from 1 to 99, for which RFC 2435 §4.2 specifies how to compute the tables.

Samples shall be full-range YCbCr as defined by JFIF (ITU-T T.871), which is what JPEG encoders and decoders assume by default.

Each JPEG frame is decoded independently, so a lost AVTPDU affects only its own frame (informative).

### 1.2 H.264

| Parameter | Value |
|-----------|-------|
| Format | CVF, `format_subtype` H264 (IEEE 1722-2016 §8.5) |
| Payload | H.264 as carried by RFC 6184, in non-interleaved mode (§4) |
| Profile | Constrained Baseline (ITU-T H.264 §A.2.1.1) |
| Level | 4.0 or lower at 720p and 1080p up to 30 frames per second: 1080p requires 4.0, and 720p requires only 3.1. An optional picture size or frame rate may need a higher level |
| Sampling | 4:2:0, 8 bits per sample |

A listener that accepts H.264 shall decode the Constrained Baseline profile up to level 4.0, at 720p and at 1080p, at every frame rate up to 30 frames per second. The H.264 stream format does not identify the profile, level or picture size (§5), so a listener cannot advertise support for only some of these streams. A listener advertises any other picture size or frame rate it decodes in its VIDEO_CLUSTER descriptor (§5).

Any H.264 decoder for the Baseline, Main or High profile can decode Constrained Baseline. Constrained Baseline has no B pictures, so pictures arrive in display order (informative).

A talker shall send its sequence and picture parameter sets in the stream before every IDR picture, and shall send an IDR picture at least once a second, so a listener that joins a stream or loses part of it resumes decoding within a second. IEEE 1722.1-2021 provides no way for a listener to request an IDR picture (informative).

A talker shall either send BT.709 limited-range colour, the usual choice for HD, or describe its colour in the stream's VUI (ITU-T H.264 Annex E). Where the stream includes such a description, the listener shall follow it.

In H.264, a lost AVTPDU can corrupt every picture up to the next IDR picture (informative).

---

## 2. Picture Sizes

Video shall have square pixels. This profile names the following picture sizes:

| Picture size | Width × height | RFC 2435 width, height (8-pixel units) |
|--------------|----------------|----------------------------------------|
| 720p | 1280 × 720 | 160, 90 |
| 1080p | 1920 × 1080 | 240, 135 |

**MJPEG.** Every talker and listener shall support 720p, so any talker and any listener share at least one picture size. A talker that offers 1080p shall also offer 720p, and a listener that accepts 1080p shall also accept 720p. Other sizes are optional.

**H.264.** A talker that offers H.264 shall offer it at 720p, at 1080p or at both, and a listener that accepts H.264 shall decode both. As H.264 encoders usually do, a talker codes a 1080p picture as 1920 × 1088 and crops it to 1080 lines in the sequence parameter set.

**Optional sizes and frame rates.** In both formats, any other picture size, such as 1280 × 960, and any frame rate above 30 frames per second are optional and allowed. A listener lists each one it accepts: among its stream formats for a picture size in MJPEG, and in its VIDEO_CLUSTER descriptor for a picture size in H.264 and for a frame rate (§5). The reservation of §4 applies at every picture size and frame rate.

A listener shall handle each frame at the picture size it was sent in. It scales the frame to its display as it chooses.

---

## 3. SR Class

Talkers and listeners shall support SR Class B. SR Class A is optional.

A talker spreads each frame over as much as one frame period (§4), far longer than Class A's 2 ms latency, so Class A offers video little benefit (informative).

---

## 4. Sending a Stream

Each AVTPDU shall be at most 1500 octets (IEEE 1722-2016 §4.4.4.10) and shall carry data from only one video frame.

**MJPEG.** A talker shall fragment each JPEG frame in order, as RFC 2435 specifies (IEEE 1722-2016 §8.4.4). It shall set the M bit in the frame's last AVTPDU (§8.4.2.3), and shall set `tv` and the presentation time in that AVTPDU only (§8.4.2.2).

**H.264.** A talker shall packetize each access unit, which is one video frame, in the non-interleaved mode of RFC 6184 (its §6.3), using single NAL unit packets, STAP-A and FU-A, in decoding order. Listeners shall accept all three packet types. Talkers shall not use STAP-B, MTAP or FU-B, the packet types of the interleaved mode, even though IEEE 1722-2016 §8.5.4 allows them. A talker shall set the M bit in the access unit's last AVTPDU (§8.5.2.4). It shall set `tv` and the presentation time in each AVTPDU that ends a NAL unit (§8.5.2.2), with the same presentation time for every NAL unit of the access unit. It shall set `ptv` and `h264_timestamp`, RFC 6184's 90 kHz timestamp, in every AVTPDU (§8.5.2.3 and §8.5.3.1).

**Reservation.** A talker shall reserve at most one AVTPDU of up to 1500 octets per Class B interval for a video stream, that is, a `MaxIntervalFrames` of 1 and a `MaxFrameSize` of at most 1500, about 49 Mb/s on the wire. A talker may reserve less, and should do so at 720p. Listeners shall accept any stream within this reservation.

**Pacing.** A talker shall send no more AVTPDUs in each Class B interval than its reservation allows, so it spreads each video frame across the frame period rather than sending it in a burst (IEEE 1722-2016 §8.1). It shall limit each frame to the data its reservation can carry in one frame period, reducing picture quality where necessary. At 30 frames per second and the largest reservation, the limit is about 195,000 octets of video data per frame. In H.264 the limit also applies to IDR pictures, which are the largest.

**Presentation time.** The capture time of a frame is the time at which its picture was sampled at the source, measured at the same point of every frame, such as the start of exposure of an image sensor or the start of the frame at a video input. A talker shall set each frame's presentation time to the capture time of the frame plus an offset that is constant for the life of the stream. The offset shall be at least the longest time the talker takes to encode a frame, plus one frame period to send it, plus the stream's maximum transit time, which by default is 50 ms for Class B (IEEE 1722-2016 Table 3). A talker shall transfer every AVTPDU of a frame to the MAC layer no later than the frame's presentation time minus the stream's maximum transit time, which is the limit of IEEE 1722-2016 §4.3.3. An offset of that size meets this limit, and gives a presentation time no earlier than the one IEEE 1722-2016 §8.2.1.1 derives from the time the complete frame is available from the encoder (informative). A listener shall present each frame at its presentation time, so it does not need to know the frame rate. A listener shall drop any frame that arrives incomplete.

Streams may use 75% of a 100 Mb/s link, and a 1080p MJPEG stream at the largest reservation takes about two-thirds of that share. This leaves room for audio but not for a second such video stream. An H.264 stream's reservation is set by its largest picture, usually an IDR picture, and is often far smaller (informative).

---

## 5. Discovery

A talker shall list each format it offers among the formats of its STREAM_OUTPUT descriptor, and a listener shall list each format it accepts among the formats of its STREAM_INPUT descriptor, using the stream formats of IEEE 1722-2016 Annex I.2.5.

The MJPEG stream format (Annex I.2.5.2) encodes the RFC 2435 type, and the width and height in RFC 2435's 8-pixel units. A listener shall therefore list both types at each picture size it accepts.

The H.264 stream format (Annex I.2.5.3) identifies only the format itself, with no profile, level or picture size. A talker that lists it shall send the Constrained Baseline profile, and a listener that lists it shall decode the streams that §1.2 requires, taking the picture size from the sequence parameter set.

Neither stream format includes the frame rate, and the H.264 stream format does not include the picture size, so the entity model states both.

**Entity model.** A talker and a listener shall describe each video stream with the following descriptors of IEEE 1722.1-2021:

| Descriptor | Requirement |
|------------|-------------|
| VIDEO_UNIT (§7.2.4) | One for the clock domain of the video stream |
| STREAM_PORT_OUTPUT or STREAM_PORT_INPUT (§7.2.13) | One in the VIDEO_UNIT for the stream of a talker or of a listener |
| VIDEO_CLUSTER (§7.2.17) | One in the stream port for each format the stream can carry: one with a `format` of MJPEG and, where the device offers or accepts H.264, one with a `format` of H264 (Table 7-30) |
| Mapping | Where the stream carries one format, a VIDEO_MAP (§7.2.20) from the stream to its cluster. Where it carries either format, no VIDEO_MAP, and a mapping read with GET_VIDEO_MAP (§7.4.47) that names the cluster of the stream's current format |

Each VIDEO_CLUSTER shall have the following values:

| Field | Value |
|-------|-------|
| `current_format_specific` and `supported_format_specifics` | The common layout of §7.3.8.1, with a `cp` of NONE (Table 7-131) and every other bit 0 |
| `supported_sizes` | Each picture size the device offers or accepts in the format of the cluster |
| `current_size` | On a talker, the picture size it sends or will send in that format |
| `supported_sampling_rates` | On a talker, each frame rate it offers. On a listener, 30 frames per second and each higher frame rate it accepts |
| `current_sampling_rate` | On a talker, the frame rate of the stream |
| `current_aspect_ratio` | 1:1 |
| `path_latency` | On a talker, the constant offset of §4 less the stream's maximum transit time, in nanoseconds. A listener should state the delay from the presentation time of a frame to its display |

The capture time of a frame is then its presentation time, less the stream's maximum transit time, less the `path_latency` of the talker's cluster (informative). Where the signal source of a cluster is its VIDEO_UNIT, its `block_latency` shall have the same value as its `path_latency`.

This profile does not specify the colour space fields of the cluster, because the stream carries its own sampling and range. A listener that lists a frame rate shall accept every lower frame rate. On a listener, the current size and the current sampling rate state the format it prefers and do not limit what it accepts.

The current sampling rate of a talker is a nominal frame rate. A talker shall send no more frames in a second than this rate, and may send fewer, for example where its encoder is slower at a large picture size.

For MJPEG, the picture size in the current stream format and the current size of the cluster shall be the same.

**Commands.** A talker and a listener shall respond to GET_VIDEO_FORMAT (§7.4.12) and GET_SAMPLING_RATE (§7.4.22) for each VIDEO_CLUSTER, and to GET_VIDEO_MAP where a stream carries either format. A talker that offers a choice shall accept the following commands, each as IEEE 1722.1-2021 specifies:

| Choice | Command |
|--------|---------|
| Format, and picture size in MJPEG | SET_STREAM_FORMAT on the STREAM_OUTPUT |
| Picture size in H.264 | SET_VIDEO_FORMAT (§7.4.11) on the H264 cluster |
| Frame rate | SET_SAMPLING_RATE (§7.4.21) on the cluster |

A talker may also provide other means of making these choices, such as a CONTROL of its own. Whatever means is used, the descriptors and the responses to these commands shall state the format, picture size and frame rate in use.

Audio that accompanies a video stream is carried in separate streams under the Basic Audio Profile. A talker derives the presentation times of both from the same capture instant, so listeners that share a time base keep them in sync (informative).

---

## 6. Conformance

| ID | Requirement | Reference |
|----|-------------|-----------|
| | **Talker and listener** | |
| BV-01 | Supports SR Class B | §3 |
| BV-31 | Has a VIDEO_UNIT with a stream port for its video stream and a VIDEO_CLUSTER for each format the stream can carry, mapped by a VIDEO_MAP, or by GET_VIDEO_MAP where the stream carries either format | §5 |
| BV-32 | Sets in each VIDEO_CLUSTER a `cp` of NONE in the common layout, an aspect ratio of 1:1, and the picture sizes and frame rates it offers or accepts | §5 |
| BV-41 | As a talker, states the constant offset of §4 less the stream's maximum transit time in the `path_latency` of each VIDEO_CLUSTER | §5 |
| BV-42 | As a listener, states the delay from the presentation time of a frame to its display in the `path_latency` of each VIDEO_CLUSTER (recommended) | §5 |
| BV-33 | Responds to GET_VIDEO_FORMAT and GET_SAMPLING_RATE for each VIDEO_CLUSTER | §5 |
| | **Talker** | |
| BV-02 | Sends progressive video without content protection, and offers each picture size it is required to offer at 30 frames per second or below | §1 |
| BV-03 | Offers MJPEG: CVF with `format_subtype` MJPEG, carrying baseline JPEG as RFC 2435 specifies, in type 0 or type 1, with full-range YCbCr samples | §1.1 |
| BV-04 | Includes the quantization tables in the first AVTPDU of every MJPEG frame, with a Q value from 128 to 255 and a non-zero Length | §1.1 |
| BV-06 | Offers MJPEG at 720p, including where it also offers 1080p | §2 |
| BV-07 | If it offers H.264, sends the Constrained Baseline profile in 4:2:0 with 8 bits per sample, and offers it at 720p or 1080p at level 4.0 or lower | §1.2, §2 |
| BV-08 | If it offers H.264, sends its sequence and picture parameter sets before every IDR picture, and an IDR picture at least once a second | §1.2 |
| BV-09 | If it offers H.264, sends BT.709 limited-range colour or describes its colour in the stream's VUI | §1.2 |
| BV-10 | Keeps each AVTPDU to at most 1500 octets, with data from only one video frame | §4 |
| BV-11 | For MJPEG, fragments each frame in order as RFC 2435 specifies, sets the M bit in the frame's last AVTPDU, and sets `tv` and the presentation time in that AVTPDU only | §4 |
| BV-12 | For H.264, uses the non-interleaved mode with only single NAL unit packets, STAP-A and FU-A; sets the M bit in the access unit's last AVTPDU; sets `tv` and one presentation time in each AVTPDU that ends a NAL unit; and sets `ptv` and `h264_timestamp` in every AVTPDU | §4 |
| BV-13 | Reserves at most one AVTPDU of up to 1500 octets per Class B interval | §4 |
| BV-14 | Sends no more AVTPDUs in each Class B interval than its reservation allows, and limits each frame to the data its reservation can carry in one frame period | §4 |
| BV-15 | Sets each frame's presentation time to its capture time plus a constant offset of at least its longest encoding time, one frame period and the stream's maximum transit time | §4 |
| BV-40 | Transfers every AVTPDU of a frame to the MAC layer no later than the frame's presentation time minus the stream's maximum transit time | §4 |
| BV-16 | Lists each format it offers among the formats of its STREAM_OUTPUT descriptor | §5 |
| BV-17 | Reports its frame rate as the current sampling rate of its VIDEO_CLUSTER descriptor, and its content protection as NONE | §5 |
| BV-28 | Offers H.264 in addition to MJPEG (recommended) | §1 |
| BV-29 | Sends video with square pixels | §2 |
| BV-30 | At 720p, reserves less than one AVTPDU of 1500 octets per Class B interval (recommended) | §4 |
| BV-35 | Sends no more frames in a second than the current sampling rate of its VIDEO_CLUSTER | §5 |
| BV-36 | Where it offers a choice, accepts SET_STREAM_FORMAT for the format and the MJPEG picture size, SET_VIDEO_FORMAT for the H.264 picture size and SET_SAMPLING_RATE for the frame rate | §5 |
| BV-37 | States the format, picture size and frame rate in use in its descriptors, whatever means selected them, with the MJPEG picture size the same in the stream format and the cluster | §5 |
| | **Listener** | |
| BV-18 | Accepts MJPEG in type 0 and in type 1 | §1.1 |
| BV-19 | Accepts MJPEG with a Q value from 128 to 255 and the tables in the stream, and with a Q value from 1 to 99 | §1.1 |
| BV-20 | Accepts MJPEG at 720p, including where it also accepts 1080p | §2 |
| BV-21 | If it accepts H.264, decodes the Constrained Baseline profile up to level 4.0 at 720p and at 1080p, at every frame rate up to 30 frames per second, taking the picture size from the sequence parameter set | §1.2, §2, §5 |
| BV-22 | If it accepts H.264, accepts single NAL unit packets, STAP-A and FU-A | §4 |
| BV-23 | If it accepts H.264, follows the colour description in the stream's VUI where there is one | §1.2 |
| BV-24 | Accepts any stream within the reservation of §4 | §4 |
| BV-25 | Presents each frame at its presentation time, and drops any frame that arrives incomplete | §4 |
| BV-26 | Handles each frame at the picture size it was sent in | §2 |
| BV-39 | Ignores a stream in a format, picture size or frame rate that it does not list, and continues to operate | §1 |
| BV-27 | Lists each format it accepts among the formats of its STREAM_INPUT descriptor, with both MJPEG types at each picture size it accepts | §5 |
| BV-38 | Accepts every frame rate up to 30 frames per second, and every frame rate below one it lists | §1, §5 |
