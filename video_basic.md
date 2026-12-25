# Basic Video Profile

This tsLAN profile specifies the basic requirements for video streaming compatibility: uncompressed raw video, and video compressed as MJPEG or H.264. The picture sizes and frame rates it requires follow the link rate of a port, and those beyond them are optional.

Talkers and listeners of this profile shall also meet the AVB Core Profile, which specifies how they synchronize, reserve bandwidth and connect their streams.

Version: 1.0-draft

---

## 1. Stream Formats

Every talker and listener shall support raw video and MJPEG, so any talker and any listener share an uncompressed format and a compressed one. H.264 is optional: talkers should offer it in addition to MJPEG, and listeners may accept it.

| Format | Kind | Talkers | Listeners |
|--------|------|---------|-----------|
| Raw video | Uncompressed | Shall offer | Shall accept |
| MJPEG | Compressed | Shall offer | Shall accept |
| H.264 | Compressed | Should offer | May accept |

In every format, video shall be progressive. The picture sizes and frame rates that a talker offers and a listener accepts depend on the link rate of the port (§2). A talker shall offer each picture size it is required to offer at a frame rate of 30 frames per second or below, so that every listener that accepts the size can accept the stream. In raw video, that frame rate shall be 24, 25 or 30 frames per second without the pull-down, which every listener accepts in raw video (§2).

These requirements are a minimum, and a requirement to offer or accept one format does not exclude another. A talker may offer, and a listener may accept, any other format, picture size and frame rate (§2). A listener lists each optional format it accepts (§5). It shall ignore a stream in a format, picture size or frame rate that it does not list, and shall continue to operate. A controller should connect a talker only to a listener that lists the format the talker sends.

MJPEG is the easier compressed format for a listener to decode, while H.264 needs a fraction of MJPEG's bandwidth, so a talker that offers both lets each listener choose (informative).

### 1.1 Raw Video

Raw video is an uncompressed picture. Only the active picture shall be carried, without blanking. Every talker shall offer, and every listener shall accept, raw video in the following format:

| Parameter | Value |
|-----------|-------|
| Format | RVF (Raw Video Format, IEEE 1722-2016 Clause 12) |
| Sampling | 4:2:2, 8 bits per sample |
| Colour | BT.709, standard dynamic range |
| Sample order | Cb, Y0, Cr, Y1 for each pair of pixels, one octet per sample (RFC 4175 §4.3) |
| Frame rate | Any frame rate that has a value in IEEE 1722-2016 Table 42 |

This format is the one that every device shares, and it does not exclude others. A talker may also offer, and a listener may also accept, raw video in any sampling, sample size, colour space and transfer function that the Extended Video Profile specifies (its §1.1), such as 4:4:4 or 10 bits per sample, without meeting that profile in full, and at any picture size and frame rate (§2). A stream that uses the user-defined value of IEEE 1722-2016 Table 40, 41 or 43, or a vendor-specific stream format (IEEE 1722-2016 Annex I.2.11), is outside this profile and is also allowed.

The one exclusion is a pixel depth, pixel format or colour space that those tables define and neither profile specifies, such as 4:2:0. A talker shall not send it, because no sample order is specified for it.

### 1.2 MJPEG

| Parameter | Value |
|-----------|-------|
| Format | CVF (Compressed Video Format, IEEE 1722-2016 Clause 8), `format_subtype` MJPEG |
| Payload | JPEG as carried by RFC 2435: baseline sequential DCT with the standard Huffman tables |
| Sampling | Type 0 (4:2:2) or type 1 (4:2:0), RFC 2435 §4.1 |

A talker may send either type, and listeners shall accept both. Types 64 and 65, which are types 0 and 1 with restart markers, are optional.

Talkers shall include the quantization tables in the first AVTPDU of every frame, with a Q value from 128 to 255 and a non-zero Length (RFC 2435 §3.1.8 and §4.2), so that a listener can decode the first complete frame it receives. Listeners shall also accept a Q value from 1 to 99, for which RFC 2435 §4.2 specifies how to compute the tables.

Samples shall be full-range YCbCr as defined by JFIF (ITU-T T.871), which is what JPEG encoders and decoders assume by default.

RFC 2435 states the width and the height of a picture in 8 bits each, in units of 8 pixels, so MJPEG carries no picture wider or higher than 2040 pixels. Each JPEG frame is decoded independently, so a lost AVTPDU affects only its own frame (informative).

### 1.3 H.264

| Parameter | Value |
|-----------|-------|
| Format | CVF, `format_subtype` H264 (IEEE 1722-2016 §8.5) |
| Payload | H.264 as carried by RFC 6184, in non-interleaved mode (§4) |
| Profile | Constrained Baseline (ITU-T H.264 §A.2.1.1) |
| Level | 5.1 or lower, and no higher than the picture needs: 3.1 at 720p and 4.0 at 1080p up to 30 frames per second, 4.2 at 1080p up to 60, and 5.1 at 2160p up to 30 |
| Sampling | 4:2:0, 8 bits per sample |

A listener that accepts H.264 shall decode the Constrained Baseline profile up to level 4.0, at 720p and at 1080p, at every frame rate up to 30 frames per second. On a port whose link operates at 1 Gb/s it shall decode up to level 4.2, and at 2.5 Gb/s or faster up to level 5.1, which are the levels that the picture sizes and frame rates of §2 need. The H.264 stream format does not identify the profile, level or picture size (§5), so a listener cannot advertise support for only some of the streams of a level. A listener advertises each picture size and frame rate it decodes in its VIDEO_CLUSTER descriptor (§5).

Any H.264 decoder for the Baseline, Main or High profile can decode Constrained Baseline. Constrained Baseline has no B pictures, so pictures arrive in display order (informative).

A talker shall send its sequence and picture parameter sets in the stream before every IDR picture, and shall send an IDR picture at least once a second, so a listener that joins a stream or loses part of it resumes decoding within a second.

IEEE 1722.1-2021 provides no way for a listener to request an IDR picture (informative).

A talker shall either send BT.709 limited-range colour, the usual choice for HD, or describe its colour in the stream's VUI (ITU-T H.264 Annex E). Where the stream includes such a description, the listener shall follow it.

In H.264, a lost AVTPDU can corrupt every picture up to the next IDR picture (informative).

---

## 2. Picture Sizes and Link Rates

Video shall have square pixels. This profile names the following picture sizes:

| Picture size | Width × height | RFC 2435 width, height (8-pixel units) |
|--------------|----------------|----------------------------------------|
| 240p | 320 × 240 | 40, 30 |
| 720p | 1280 × 720 | 160, 90 |
| 1080p | 1920 × 1080 | 240, 135 |
| 2160p | 3840 × 2160 | Not carried by MJPEG (§1.2) |

The picture sizes and frame rates that this profile requires depend on the rate at which the link of a port operates. They are stated for compressed video, which is MJPEG, H.264 and any other compressed format that a tsLAN profile specifies, and for raw video.

**Listeners.** On each port that carries video streams, a listener shall accept:

| Link rate of the port | Compressed video up to | Raw video up to |
|-----------------------|------------------------|-----------------|
| 100 Mb/s | 720p at 30 frames per second | 240p at 30 frames per second |
| 1 Gb/s | 1080p at 60 frames per second | 720p at 30 frames per second |
| 2.5 Gb/s or faster | 2160p at 30 frames per second, and 1080p at 60 | 1080p at 30 frames per second |

A listener shall accept every named picture size up to the one in the table. It shall do so in raw video, in MJPEG, and in every other compressed format that it lists, as far as the format carries the picture size. MJPEG does not carry 2160p, so that size applies to a listener that accepts H.264.

In a compressed format, a listener shall accept each of these picture sizes at every frame rate up to the one in the table. A listener lists each raw video format by its frame rate (§5), so in raw video it shall accept each picture size at 24, 25 and 30 frames per second without the pull-down. Every other frame rate is optional in raw video, as is the pull-down.

**Talkers.** On each port that carries video streams, a talker shall offer at least:

| Link rate of the port | Compressed video | Raw video |
|-----------------------|------------------|-----------|
| 100 Mb/s | 720p at 30 frames per second | 240p at 30 frames per second |
| 1 Gb/s | 1080p at 30 frames per second | 240p at 30 frames per second |
| 2.5 Gb/s or faster | 1080p at 60 frames per second | 240p at 30 frames per second |

A talker shall offer the compressed picture size of the table in MJPEG or in another compressed format that it offers, at the highest frame rate of its source up to the one in the table. A talker whose source provides no picture that large or that fast shall offer the largest named picture size and the highest frame rate that it does provide. Every talker shall offer MJPEG at 720p, and raw video at 240p, so any talker and any listener share a picture size in each. A talker that offers a larger size in a format shall also offer each smaller named size down to these.

**Link rate.** A link rate between two rows shall have the requirements of the lower row. The requirement applies to each port separately, and to the rate in use where a link operates below the highest rate of its port, as it does when the port is connected to a slower one.

**H.264.** A talker that offers H.264 shall offer it at 720p, at 1080p or at both. As H.264 encoders usually do, a talker codes a 1080p picture as 1920 × 1088 and crops it to 1080 lines in the sequence parameter set.

**Optional sizes and frame rates.** In every format, any other picture size, such as 1280 × 960, and any higher frame rate are optional and allowed. A listener lists each one it accepts: among its stream formats for MJPEG and raw video, and in its VIDEO_CLUSTER descriptor for a picture size in H.264 and for a frame rate in MJPEG and H.264 (§5). The reservations of §4 apply at every picture size and frame rate.

A listener shall handle each frame at the picture size it was sent in. It scales the frame to its display as it chooses.

---

## 3. SR Class

Talkers and listeners shall support SR Class B. SR Class A is optional. A talker that supports Class A should send raw video in it wherever the path to the listener supports it.

A talker spreads each compressed frame over as much as one frame period (§4), far longer than Class A's 2 ms latency, so Class A offers compressed video little benefit, while raw video is sent line by line and gains from it (informative).

---

## 4. Sending a Stream

Each AVTPDU shall be at most 1500 octets (IEEE 1722-2016 §4.4.4.10) and shall carry data from only one video frame. The rest of this section applies to MJPEG and H.264, and §4.1 applies to raw video.

**MJPEG.** A talker shall fragment each JPEG frame in order, as RFC 2435 specifies (IEEE 1722-2016 §8.4.4). It shall set the M bit in the frame's last AVTPDU (§8.4.2.3), and shall set `tv` and the presentation time in that AVTPDU only (§8.4.2.2).

**H.264.** A talker shall packetize each access unit, which is one video frame, in the non-interleaved mode of RFC 6184 (its §6.3), using single NAL unit packets, STAP-A and FU-A, in decoding order. Listeners shall accept all three packet types. Talkers shall not use STAP-B, MTAP or FU-B, the packet types of the interleaved mode, even though IEEE 1722-2016 §8.5.4 allows them. A talker shall set the M bit in the access unit's last AVTPDU (§8.5.2.4). It shall set `tv` and the presentation time in each AVTPDU that ends a NAL unit (§8.5.2.2), with the same presentation time for every NAL unit of the access unit. It shall set `ptv` and `h264_timestamp`, RFC 6184's 90 kHz timestamp, in every AVTPDU (§8.5.2.3 and §8.5.3.1).

**Reservation.** A talker shall reserve a `MaxFrameSize` of at most 1500 octets for an MJPEG or H.264 stream, and a `MaxIntervalFrames` per Class B interval no greater than the following:

| Link rate of the talker's port | `MaxIntervalFrames` | On the wire |
|--------------------------------|---------------------|-------------|
| 100 Mb/s | 1 | About 49 Mb/s |
| 1 Gb/s | 4 | About 197 Mb/s |
| 2.5 Gb/s or faster | 8 | About 395 Mb/s |

Whatever its link rate, a talker shall reserve a `MaxIntervalFrames` of no more than 1 for a stream at 720p or smaller at up to 30 frames per second, so that the stream fits a link of 100 Mb/s. A talker may reserve less than these limits, and should do so at 720p. A listener shall accept any stream within the limit for the link rate of its own port.

**Pacing.** A talker shall send no more AVTPDUs in each Class B interval than its reservation allows, so it spreads each video frame across the frame period and does not send it in a burst (IEEE 1722-2016 §8.1). It shall limit each frame to the data its reservation can carry in one frame period, reducing picture quality where necessary. At 30 frames per second and a `MaxIntervalFrames` of 1, the limit is about 195,000 octets of video data per frame. In H.264 the limit also applies to IDR pictures, which are the largest.

**Presentation time.** The capture time of a frame is the time at which its picture was sampled at the source, measured at the same point of every frame, such as the start of exposure of an image sensor or the start of the frame at a video input. A talker shall set each frame's presentation time to the capture time of the frame plus an offset that is constant for the life of the stream. The offset shall be at least the longest time the talker allows for encoding a frame, plus one frame period to send it, plus the stream's maximum transit time, which by default is 50 ms for Class B (IEEE 1722-2016 Table 3). A talker shall fix the offset before it sends the stream's first frame. A talker shall transfer every AVTPDU of a frame to the MAC layer no later than the frame's presentation time minus the stream's maximum transit time, which is the limit of IEEE 1722-2016 §4.3.3. It shall send no AVTPDU of a frame that it cannot send complete by that time, such as a frame whose encoding took longer than the time allowed. A listener shall present each frame at its presentation time, so it does not need to know the frame rate. A listener shall drop any frame that arrives incomplete.

The offset above meets the limit of IEEE 1722-2016 §4.3.3, and gives a presentation time no earlier than the one IEEE 1722-2016 §8.2.1.1 derives from the time the complete frame is available from the encoder (informative).

Streams may use 75% of a 100 Mb/s link, and an MJPEG stream with a `MaxIntervalFrames` of 1 takes about two-thirds of that share. This leaves room for audio but not for a second such video stream. An H.264 stream's reservation is set by its largest picture, usually an IDR picture, and is often far smaller. A stream reserved with a `MaxIntervalFrames` above 1 does not fit a link of 100 Mb/s, so its reservation fails toward a listener on such a link (informative).

**Falling back.** A talker cannot see the link rate of a listener. Where a stream that it declared with a `MaxIntervalFrames` above 1 has a listener whose reservation fails for lack of bandwidth, and no listener that receives the stream, the talker shall withdraw the declaration and declare the stream again with a `MaxIntervalFrames` of 1, reducing the picture size, the frame rate or the picture quality as the smaller reservation needs.

### 4.1 Raw Video

**Packets.** A talker shall divide each line into AVTPDUs as IEEE 1722-2016 §12.2.19 specifies, with a `num_lines` of 0 and the smallest number of AVTPDUs for which the video payload does not exceed 1468 octets, as follows:

| Picture width | AVTPDUs per line | Video payload (octets) | AVTPDU size (octets) |
|---------------|------------------|------------------------|----------------------|
| 320 | 1 | 640 | 672 |
| 1280 | 2 | 1280 | 1312 |
| 1920 | 3 | 1280 | 1312 |

The same rule applies to a picture width that the table does not list. All AVTPDUs of a stream therefore have the same size. Where a line does not fill its last AVTPDU, the talker shall pad that AVTPDU after the last sample of the line, and the listener shall ignore the padding.

**Header fields.** A talker shall set the fields of each AVTPDU as IEEE 1722-2016 §12.2 specifies. For the format of §1.1 they have the following values, and for an optional format `evt`, `pixel_depth`, `pixel_format` and `colorspace` have the values of the Extended Video Profile (its §4):

| Field | Value |
|-------|-------|
| `active_pixels` | The picture width |
| `total_lines` | The picture height |
| `ap` | 1 |
| `f`, `i`, `evt` | 0 |
| `ef` | 1 in the last AVTPDU of each frame, otherwise 0 |
| `pd` | 1 where the frame rate has the 1000/1001 pull-down, otherwise 0 |
| `pixel_depth` | 1, for 8 bits (Table 40) |
| `pixel_format` | 3, for 4:2:2 (Table 41) |
| `frame_rate` | The value of Table 42 for the frame rate |
| `colorspace` | 8, for BT.709 (Table 43) |
| `line_number` | The line of the picture, from 1 |
| `i_seq_num` | The position of the AVTPDU in its line, from 0 |

A listener shall ignore `evt` unless it also meets the Extended Video Profile, which assigns its values.

**Reservation.** A talker shall reserve a `MaxFrameSize` equal to the AVTPDU size of its format. Its `MaxIntervalFrames` shall be the picture height multiplied by the frame rate and by the AVTPDUs per line, divided by the number of class intervals per second (8000 for Class A, 4000 for Class B), and rounded up. A frame rate with the pull-down shall be counted at its nominal value. A talker shall send no more AVTPDUs in each class interval than its reservation allows.

A raw video stream at 30 frames per second therefore reserves the following (informative):

| Picture size | `MaxIntervalFrames`, Class A | Reserved, Class A | `MaxIntervalFrames`, Class B | Reserved, Class B |
|--------------|------------------------------|-------------------|------------------------------|-------------------|
| 240p | 1 | 46 Mb/s | 2 | 46 Mb/s |
| 720p | 6 | 0.52 Gb/s | 11 | 0.48 Gb/s |
| 1080p | 13 | 1.13 Gb/s | 25 | 1.08 Gb/s |

**Presentation time.** A talker shall set `tv` and the presentation time in the first AVTPDU of each line, and in no other (IEEE 1722-2016 §12.2.2). As for an audio stream, the presentation time is measured from the transfer of the samples to the MAC layer, the Ingress Time Reference Plane of IEEE 1722-2016 §4.3.3. The presentation time of a line shall be the time at which the talker transfers the line's first AVTPDU to the MAC layer, plus the stream's maximum transit time, which by default is 2 ms for Class A and 50 ms for Class B (IEEE 1722-2016 Table 3). The delay from the capture time of a line to that transfer shall be constant for the life of the stream.

A listener shall present each line at its presentation time. A listener that displays whole pictures may instead present every line of a picture at the presentation time of the picture's last line. Such a listener shall include the time from the presentation time of the first line to that of the last, which is one frame period less the time of one line, in the `path_latency` of its VIDEO_CLUSTER (§5).

**Loss.** A listener shall keep its line and frame timing through the loss of an AVTPDU, and shall take the position of each AVTPDU from `line_number` and `i_seq_num`.

---

## 5. Discovery

A talker shall list each format it offers among the formats of its STREAM_OUTPUT descriptor, and a listener shall list each format it accepts among the formats of its STREAM_INPUT descriptor, using the stream formats of IEEE 1722-2016 Annex I.2.5 for MJPEG and H.264 and of Annex I.2.9 for raw video.

The MJPEG stream format (Annex I.2.5.2) encodes the RFC 2435 type, and the width and height in RFC 2435's 8-pixel units. A listener shall therefore list both types at each picture size it accepts.

The H.264 stream format (Annex I.2.5.3) identifies only the format itself, with no profile, level or picture size. A talker that lists it shall send the Constrained Baseline profile, and a listener that lists it shall decode the streams that §1.3 requires, taking the picture size from the sequence parameter set.

The raw video stream format (Annex I.2.9) carries the picture size, the frame rate, the sampling, the sample size and the colour space, so a listener lists each raw video format it accepts.

A STREAM_INPUT descriptor holds at most 46 formats (IEEE 1722.1-2021 §7.2.6). A listener that accepts more formats than one descriptor holds may divide them among several STREAM_INPUTs, and shall list each format it accepts in at least one of them. A controller shall look for a format among all the STREAM_INPUTs of a listener.

Neither compressed stream format includes the frame rate, and the H.264 stream format does not include the picture size, so the entity model states both.

**Entity model.** A device may carry its formats in one stream or in separate streams. A talker and a listener shall describe each video stream with the following descriptors of IEEE 1722.1-2021:

| Descriptor | Requirement |
|------------|-------------|
| VIDEO_UNIT (§7.2.4) | One for the clock domain of the video stream |
| STREAM_PORT_OUTPUT or STREAM_PORT_INPUT (§7.2.13) | One in the VIDEO_UNIT for the stream of a talker or of a listener |
| VIDEO_CLUSTER (§7.2.17) | One in the stream port for each format the stream can carry, with a `format` of MJPEG, of RVF for raw video or of H264 (Table 7-30) |
| Mapping | Where the stream carries one format, a VIDEO_MAP (§7.2.20) from the stream to its cluster. Where it carries more than one, no VIDEO_MAP, and a mapping read with GET_VIDEO_MAP (§7.4.47) that names the cluster of the stream's current format |

Each VIDEO_CLUSTER shall have the following values:

| Field | Value |
|-------|-------|
| `current_format_specific` and `supported_format_specifics` | The common layout of §7.3.8.1 |
| `supported_sizes` | Each picture size the device offers or accepts in the format of the cluster |
| `current_size` | On a talker, the picture size it sends or will send in that format |
| `supported_sampling_rates` | On a talker, each frame rate it offers. On a listener, the highest frame rate that §2 requires of it and each higher frame rate it accepts |
| `current_sampling_rate` | On a talker, the frame rate of the stream |
| `current_aspect_ratio` | 1:1 |
| `path_latency` | On a talker, in nanoseconds: for MJPEG and H.264, the constant offset of §4 less the stream's maximum transit time, and for raw video, the constant delay from the capture time of a line to the transfer of its first AVTPDU to the MAC layer (§4.1). A listener should state the delay from the presentation time of a frame or line to its display. A value of 0 means that the delay is not stated |
| `current_color_space` | In a raw video cluster, YUV422_PACKED for the format of §1.1 (Table 7-139), or the value of the Extended Video Profile for an optional format |

The capture time of a frame or line is then its presentation time, less the stream's maximum transit time, less the `path_latency` of the talker's cluster (informative).

A `path_latency` of 0 means that the delay is not stated. A talker shall therefore not state 0, and a listener that does not state its delay sets the field to 0. A device that reads 0 from the cluster of another device has no stated delay to use.

Where the signal source of a cluster is its VIDEO_UNIT, its `block_latency` shall have the same value as its `path_latency`.

This profile does not specify the colour space fields of an MJPEG or H264 cluster, because the stream carries its own sampling and range. A listener that lists a frame rate for MJPEG or H.264 shall accept every lower frame rate at that picture size. On a listener, the current size and the current sampling rate state the format it prefers and do not limit what it accepts.

The current sampling rate of a talker is a nominal frame rate. A talker shall send no more frames in a second than this rate, and may send fewer, for example where its encoder is slower at a large picture size.

For MJPEG and raw video, the picture size in the current stream format and the current size of the cluster shall be the same, and for raw video so shall the frame rate and the current sampling rate.

**Commands.** A talker and a listener shall respond to GET_VIDEO_FORMAT (§7.4.12) and GET_SAMPLING_RATE (§7.4.22) for each VIDEO_CLUSTER, and to GET_VIDEO_MAP where a stream carries more than one format. A talker that offers a choice shall accept the following commands, each as IEEE 1722.1-2021 specifies:

| Choice | Command |
|--------|---------|
| Format, picture size in MJPEG, and picture size and frame rate in raw video | SET_STREAM_FORMAT on the STREAM_OUTPUT |
| Picture size in H.264 | SET_VIDEO_FORMAT (§7.4.11) on the H264 cluster |
| Frame rate in MJPEG and H.264 | SET_SAMPLING_RATE (§7.4.21) on the cluster |

A talker may also provide other means of making these choices, such as a CONTROL of its own. Whatever means is used, the descriptors and the responses to these commands shall state the format, picture size and frame rate in use.

Audio that accompanies a video stream shall be carried in separate streams, and a device that sends or receives such audio shall meet the Basic Audio Profile for it. A talker shall measure the capture times of the audio and of the video against the same clock, so that a sample and a frame captured at the same instant have the same capture time when each is recovered from its presentation time and the `path_latency` of its cluster.

A listener that presents both can then keep them in sync (informative).

**Pairing.** IEEE 1722.1 has no field that says which audio accompanies which video, so the index of the units states it. The audio that accompanies the video of a VIDEO_UNIT is the audio of the AUDIO_UNIT that has the same index in the same configuration, in the same direction: the audio stream outputs of that AUDIO_UNIT accompany the video stream outputs of the VIDEO_UNIT, and its audio stream inputs accompany the video stream inputs.

- A talker and a listener shall number their units in this way. A device with two cameras, each with its own microphone, therefore has two VIDEO_UNITs and two AUDIO_UNITs.
- Audio that accompanies no video shall be in an AUDIO_UNIT whose index is not that of a VIDEO_UNIT with a stream in the same direction.
- Where the audio and the video are sent, or received, by separate entities that are used together, such as a camera and a separate microphone, each entity should set ASSOCIATION_ID_SUPPORTED and ASSOCIATION_ID_VALID and the same `association_id` (IEEE 1722.1-2021 §6.2.2.21). The units of the two entities are then paired by index in the same way.
- A talker shall be able to send the audio streams and the video streams of a pair at the same time.
- Where the source of a video stream that has paired audio is an image sensor, the talker should take as the capture time of a frame (§4) the middle of the exposure of the picture's middle line. A sensor exposes each line for some time, and often one line after another. This point is the middle of the time over which the picture was sampled.
- A listener that presents a video stream and the audio paired with it should present both the same time after their capture. With *A* the time from a sample's presentation time to its sound, *V* the time from a picture's presentation time to its appearance on the display, *Ta* and *Tv* the maximum transit times of the audio stream and the video stream, and *La* and *Lv* the `path_latency` of the talker's audio and video clusters, the listener uses the delay *D* = max(*Ta* + *La* + *A*, *Tv* + *Lv* + *V*), and holds back whichever of the two would be early, so that both are presented *D* after capture. *La* is the `path_latency` of the AUDIO_CLUSTER that the talker maps to the audio channels the listener presents. Where those channels map to clusters whose values differ, *La* is the largest of them. *Lv* is the `path_latency` of the VIDEO_CLUSTER of the format that the stream carries.
- A controller that binds a video stream input to a video stream output should also bind the audio stream inputs paired with that input to the audio stream outputs paired with that output, and should show each pair to a person as one source or one destination.

A pairing does not limit what a controller may bind. Either stream of a pair may be bound alone, or to a stream outside the pair.

---

## 6. Conformance

In the Status column, M is mandatory, R is recommended and O is optional.

| ID | Requirement | Status | Reference |
|----|-------------|--------|-----------|
| | **Talker and listener** | | |
| BV-01 | Supports SR Class B | M | §3 |
| BV-31 | Has a VIDEO_UNIT with a stream port for each video stream and a VIDEO_CLUSTER for each format the stream can carry, mapped by a VIDEO_MAP, or by GET_VIDEO_MAP where the stream carries more than one format | M | §5 |
| BV-32 | Sets in each VIDEO_CLUSTER the common layout of the format-specific fields, an aspect ratio of 1:1, and the picture sizes and frame rates it offers or accepts | M | §5 |
| BV-33 | Responds to GET_VIDEO_FORMAT and GET_SAMPLING_RATE for each VIDEO_CLUSTER | M | §5 |
| BV-41 | As a talker, states in the `path_latency` of each VIDEO_CLUSTER the constant offset of §4 less the stream's maximum transit time for MJPEG and H.264, and the constant delay from capture to the MAC layer for raw video, and never states 0 | M | §5 |
| BV-42 | As a listener, states the delay from the presentation time of a frame or line to its display in the `path_latency` of each VIDEO_CLUSTER | R | §5 |
| BV-43 | Lists each raw video format it offers or accepts with the raw video stream format, and has for raw video a VIDEO_CLUSTER with a `format` of RVF, a `current_color_space` of YUV422_PACKED, and the size and sampling rate of the current stream format | M | §5 |
| BV-58 | Carries audio that accompanies its video in separate streams, and meets the Basic Audio Profile for it | M | §5 |
| BV-59 | As a talker, measures the capture times of accompanying audio and of video against the same clock, so that a sample and a frame captured at the same instant have the same capture time as recovered from their presentation times and `path_latency` | M | §5 |
| BV-62 | Gives the audio that accompanies the video of a VIDEO_UNIT an AUDIO_UNIT of the same index, in the same direction, and gives audio that accompanies no video an AUDIO_UNIT of another index | M | §5 |
| BV-63 | Where its accompanying audio or video is in a separate entity, sets ASSOCIATION_ID_SUPPORTED, ASSOCIATION_ID_VALID and the same `association_id` as that entity | R | §5 |
| | **Talker** | | |
| BV-02 | Sends progressive video, and offers each picture size it is required to offer at 30 frames per second or below | M | §1 |
| BV-03 | Offers MJPEG: CVF with `format_subtype` MJPEG, carrying baseline JPEG as RFC 2435 specifies, in type 0 or type 1, with full-range YCbCr samples | M | §1.2 |
| BV-04 | Includes the quantization tables in the first AVTPDU of every MJPEG frame, with a Q value from 128 to 255 and a non-zero Length | M | §1.2 |
| BV-06 | Offers MJPEG at 720p, including where it also offers a larger size | M | §2 |
| BV-07 | If it offers H.264, sends the Constrained Baseline profile in 4:2:0 with 8 bits per sample, at level 5.1 or lower and no higher than the picture needs, and offers it at 720p or 1080p | M | §1.3, §2 |
| BV-08 | If it offers H.264, sends its sequence and picture parameter sets before every IDR picture, and an IDR picture at least once a second | M | §1.3 |
| BV-09 | If it offers H.264, sends BT.709 limited-range colour or describes its colour in the stream's VUI | M | §1.3 |
| BV-10 | Keeps each AVTPDU to at most 1500 octets, with data from only one video frame | M | §4 |
| BV-11 | For MJPEG, fragments each frame in order as RFC 2435 specifies, sets the M bit in the frame's last AVTPDU, and sets `tv` and the presentation time in that AVTPDU only | M | §4 |
| BV-12 | For H.264, uses the non-interleaved mode with only single NAL unit packets, STAP-A and FU-A; sets the M bit in the access unit's last AVTPDU; sets `tv` and one presentation time in each AVTPDU that ends a NAL unit; and sets `ptv` and `h264_timestamp` in every AVTPDU | M | §4 |
| BV-13 | For MJPEG and H.264, reserves a `MaxFrameSize` of at most 1500 octets and, per Class B interval, a `MaxIntervalFrames` of at most 1 on a port at 100 Mb/s, 4 at 1 Gb/s and 8 at 2.5 Gb/s or faster, and of 1 at any link rate for a stream at 720p or smaller at up to 30 frames per second | M | §4 |
| BV-14 | For MJPEG and H.264, sends no more AVTPDUs in each Class B interval than its reservation allows, and limits each frame to the data its reservation can carry in one frame period | M | §4 |
| BV-15 | For MJPEG and H.264, sets each frame's presentation time to its capture time plus a constant offset, fixed before the stream's first frame, of at least the longest encoding time it allows, one frame period and the stream's maximum transit time | M | §4 |
| BV-16 | Lists each format it offers among the formats of its STREAM_OUTPUT descriptor | M | §5 |
| BV-17 | Reports its frame rate as the current sampling rate of its VIDEO_CLUSTER descriptor | M | §5 |
| BV-28 | Offers H.264 in addition to MJPEG | R | §1 |
| BV-29 | Sends video with square pixels | M | §2 |
| BV-30 | At 720p in MJPEG or H.264, reserves less than one AVTPDU of 1500 octets per Class B interval | R | §4 |
| BV-35 | Sends no more frames in a second than the current sampling rate of its VIDEO_CLUSTER | M | §5 |
| BV-36 | Where it offers a choice, accepts SET_STREAM_FORMAT for the format, the MJPEG picture size and the raw video picture size and frame rate, SET_VIDEO_FORMAT for the H.264 picture size, and SET_SAMPLING_RATE for the MJPEG and H.264 frame rate | M | §5 |
| BV-37 | States the format, picture size and frame rate in use in its descriptors, whatever means selected them, with the MJPEG and raw video picture size the same in the stream format and the cluster | M | §5 |
| BV-40 | For MJPEG and H.264, transfers every AVTPDU of a frame to the MAC layer no later than the frame's presentation time minus the stream's maximum transit time, and sends no AVTPDU of a frame that it cannot send complete by then | M | §4 |
| BV-44 | Offers raw video in RVF with the active picture only, in at least 4:2:2 at 8 bits per sample in BT.709, with the samples in the order Cb, Y0, Cr, Y1 | M | §1.1 |
| BV-45 | Offers raw video at 240p at 24, 25 or 30 frames per second without the pull-down, including where it also offers a larger size | M | §2 |
| BV-46 | On a port at 1 Gb/s, offers 1080p in a compressed format, and on a port at 2.5 Gb/s or faster offers it at up to 60 frames per second, or offers the largest named picture size and the highest frame rate its source provides | M | §2 |
| BV-47 | Where it offers a larger picture size in a format, also offers each smaller named size down to 720p in MJPEG and H.264 and to 240p in raw video | M | §2 |
| BV-48 | Sends no pixel depth, pixel format or colour space that IEEE 1722-2016 defines and neither this profile nor the Extended Video Profile specifies; any that either profile specifies is allowed | M | §1.1 |
| BV-49 | For raw video, divides each line into the AVTPDUs of §4.1, all of the same size, with a `num_lines` of 0, and pads the last AVTPDU of a line that does not fill it | M | §4.1 |
| BV-50 | For raw video, sets the header fields of §4.1 | M | §4.1 |
| BV-51 | For raw video, reserves the `MaxFrameSize` and `MaxIntervalFrames` of its format and class, and sends no more AVTPDUs in each class interval than it reserved | M | §4.1 |
| BV-52 | For raw video, sets `tv` and the presentation time in the first AVTPDU of each line only, as the time of that AVTPDU's transfer to the MAC layer plus the stream's maximum transit time, and keeps the delay from capture to that transfer constant | M | §4.1 |
| BV-53 | If it supports Class A, sends raw video in Class A wherever the path to the listener supports it | R | §3 |
| BV-60 | For MJPEG and H.264, declares a stream again with a `MaxIntervalFrames` of 1 where its declaration with more has a listener whose reservation fails for lack of bandwidth and no listener that receives it | M | §4 |
| BV-66 | Can send the audio streams and the video streams of a pair at the same time | M | §5 |
| BV-67 | Where the source of video that has paired audio is an image sensor, takes as the capture time of a frame the middle of the exposure of the picture's middle line | R | §5 |
| | **Listener** | | |
| BV-18 | Accepts MJPEG in type 0 and in type 1 | M | §1.2 |
| BV-19 | Accepts MJPEG with a Q value from 128 to 255 and the tables in the stream, and with a Q value from 1 to 99 | M | §1.2 |
| BV-20 | Accepts MJPEG at 720p, including where it also accepts a larger size | M | §2 |
| BV-21 | If it accepts H.264, decodes the Constrained Baseline profile up to level 4.0 at 720p and at 1080p, at every frame rate up to 30 frames per second, taking the picture size from the sequence parameter set | M | §1.3, §2, §5 |
| BV-22 | If it accepts H.264, accepts single NAL unit packets, STAP-A and FU-A | M | §4 |
| BV-23 | If it accepts H.264, follows the colour description in the stream's VUI where there is one | M | §1.3 |
| BV-24 | Accepts any MJPEG or H.264 stream within the reservation limit of §4 for the link rate of its port | M | §4 |
| BV-25 | Presents each MJPEG or H.264 frame at its presentation time, and drops any frame that arrives incomplete | M | §4 |
| BV-26 | Handles each frame at the picture size it was sent in | M | §2 |
| BV-27 | Lists each format it accepts among the formats of a STREAM_INPUT descriptor, with both MJPEG types at each picture size it accepts, and each raw video picture size and frame rate it accepts | M | §5 |
| BV-38 | In MJPEG and H.264, accepts every frame rate up to the one that §2 requires for the link rate of its port, and every frame rate below one it lists | M | §2, §5 |
| BV-39 | Ignores a stream in a format, picture size or frame rate that it does not list, and continues to operate | M | §1 |
| BV-54 | Accepts raw video in the format of §1.1 at 24, 25 and 30 frames per second without the pull-down, at every named picture size up to the one that §2 requires for the link rate of its port: 240p at 100 Mb/s, 720p at 1 Gb/s, and 1080p at 2.5 Gb/s or faster | M | §2 |
| BV-55 | Accepts, in MJPEG and in every other compressed format it lists, every named picture size and frame rate that the format carries up to those that §2 requires for the link rate of its port: 720p at 30 frames per second at 100 Mb/s, 1080p at 60 at 1 Gb/s, and 2160p at 30 and 1080p at 60 at 2.5 Gb/s or faster | M | §2 |
| BV-56 | If it accepts H.264, decodes the Constrained Baseline profile up to level 4.2 on a port at 1 Gb/s, and up to level 5.1 on a port at 2.5 Gb/s or faster | M | §1.3 |
| BV-57 | Presents each line of raw video at its presentation time, or each whole picture at the presentation time of its last line, keeps its line and frame timing through a lost AVTPDU, takes the position of each AVTPDU from `line_number` and `i_seq_num`, and ignores padding | M | §4.1 |
| BV-61 | If it presents whole pictures of raw video, includes the time from the presentation time of a picture's first line to that of its last in the `path_latency` of its VIDEO_CLUSTER | M | §4.1 |
| BV-64 | Presents a video stream and the audio paired with it the same time after their capture, using the `path_latency` of the talker's clusters for the audio channels and the video format it presents | R | §5 |
| | **Controller** | | |
| BV-65 | Binds the paired audio streams when it binds a video stream, and shows each pair as one source or one destination | R | §5 |
