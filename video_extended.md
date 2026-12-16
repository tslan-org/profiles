# Extended Video Profile

This tsLAN profile specifies the extended requirements for video streaming compatibility: raw video beyond that of the Basic Video Profile, up to 4320p at 120 frames per second, with more samplings, sample sizes, colour spaces and transfer functions. All requirements of the Basic Video Profile apply, with the following additions.

Version: 0.9-draft

---

## 1. Stream Formats

The Basic Video Profile requires raw video up to 1080p at 30 frames per second, in 4:2:2 at 8 bits per sample. Every talker and listener of this profile shall also support the raw video of §1.1. JPEG XS and the Main and High profiles of H.264 are optional.

| Format | Talkers | Listeners |
|--------|---------|-----------|
| Raw video of §1.1 | Shall offer | Shall accept |
| JPEG XS | May offer | May accept |
| H.264 in the Main or High profile | May offer | May accept |

The requirements of the Basic Video Profile on picture size, frame rate and reservation apply to MJPEG, to H.264 in the Constrained Baseline profile and to raw video as that profile specifies them. The formats of this profile have the limits of §1.1, §1.2 and §1.3. Video shall be sent without content protection in every format.

Sound that accompanies the picture at its source shall be carried in a separate stream under the Basic Audio Profile at 48 kHz, with presentation times taken from the same capture instant.

### 1.1 Raw Video

Raw video is an uncompressed picture. The picture may come from or go to an HDMI connector, a DisplayPort connector, an SDI connector or an image sensor. Only the active picture shall be carried. The blanking, the sound and the control data of the connector shall not be carried. The picture shall be progressive. This profile specifies raw video with the following parameters:

| Parameter | Value |
|-----------|-------|
| Format | RVF (Raw Video Format, IEEE 1722-2016 Clause 12) |
| Payload | The active picture only, without blanking lines |
| Scanning | Progressive |
| Picture size | 1280 × 720, 1920 × 1080, 3840 × 2160 or 7680 × 4320 |
| Frame rate | 24, 25, 30, 50, 60, 100 or 120 Hz, with or without the 1000/1001 pull-down |
| Sampling | 4:4:4 or 4:2:2, 8 or 10 bits per sample |
| Colour | sRGB, BT.709 or BT.2020 |
| Transfer function | Standard dynamic range, HLG or PQ |

The required formats of a port depend on the rate at which its link operates:

| Link rate of the port | Required formats |
|-----------------------|----------------------------------------|
| 100 Mb/s | Those of the Basic Video Profile |
| 1 Gb/s | Those of the Basic Video Profile, which include raw video at 1280 × 720 up to 30 Hz in 4:2:2 |
| 2.5 Gb/s | Those above, and raw video at 1280 × 720 up to 60 Hz and 1920 × 1080 up to 30 Hz |
| 5 Gb/s | Those above, and raw video at 1280 × 720 up to 120 Hz and 1920 × 1080 up to 60 Hz |
| 10 Gb/s | Those above, and raw video at 1920 × 1080 up to 120 Hz and 3840 × 2160 up to 30 Hz |
| 25 Gb/s | Those above, and raw video at 3840 × 2160 up to 60 Hz |
| 40 Gb/s | Those above, and raw video at 3840 × 2160 up to 120 Hz and 7680 × 4320 up to 30 Hz |
| 100 Gb/s | Those above, and raw video at 7680 × 4320 up to 60 Hz |
| 200 Gb/s or faster | Those above, and raw video at 7680 × 4320 up to 120 Hz |

On each port that carries video streams, a listener shall accept raw video in every picture size and frame rate required for that port's link rate, at 8 bits per sample, in standard dynamic range. At 1 Gb/s it shall accept them in 4:2:2 in BT.709. At 2.5 Gb/s or faster it shall accept them in both samplings, in sRGB and in BT.709. A link rate between two rows shall have the requirements of the lower row. The requirement applies to each port separately, and to the rate in use where a link operates below the highest rate of its port, as it does when the port is connected to a slower one. A port whose link operates at 100 Mb/s shall continue to meet the Basic Video Profile, whose raw video at 320 × 240 is the only raw video that fits such a link, and may carry H.264 in the Main or High profile (§1.3).

On each port whose link operates at 1 Gb/s or faster, a talker shall offer 1280 × 720 at a frame rate of 30 Hz or below, in 4:2:2 at 8 bits per sample, in BT.709, in standard dynamic range. A talker and a listener whose links both operate at 1 Gb/s or faster therefore share this format as well as the smaller one of the Basic Video Profile. On each port, a talker should also offer the largest picture size and the highest frame rate of its source that are required for that port's link rate.

Every other format is optional for a talker. For a listener, samples of 10 bits, BT.2020, HLG, PQ, 4:4:4 at 1 Gb/s, and the picture sizes and frame rates required only at higher link rates are optional. A listener lists each optional format it accepts among its stream formats (§4). It shall ignore a stream in a format that it does not list, and a controller should connect a talker only to a listener that lists the format the talker sends.

These requirements are a minimum, as in the Basic Video Profile. A talker may offer, and a listener may accept, any other picture size, such as 2560 × 1440, and any other frame rate that has a value in IEEE 1722-2016 Table 42. The rules of §3 apply to such a format.

A talker shall not send a pixel depth, pixel format or colour space that IEEE 1722-2016 Tables 40, 41 and 43 define and this section does not list, because this profile specifies no sample order or packing for them. A stream that uses the user-defined value of one of those tables, or a vendor-specific stream format (IEEE 1722-2016 Annex I.2.11), is outside this profile and is allowed.

Within each line, the samples shall have the order and packing of RFC 4175 §4.3:

| Sampling | Order of the samples |
|----------|----------------------|
| 4:2:2, BT.709 or BT.2020 | Cb, Y0, Cr, Y1 for each pair of pixels |
| 4:4:4, BT.709 or BT.2020 | Cb, Y, Cr for each pixel |
| 4:4:4, sRGB | R, G, B for each pixel |

A sample of 8 bits shall occupy one octet. Samples of 10 bits shall follow one another without padding, the most significant bit first, so that two pixels of 4:2:2 take 5 octets and four pixels of 4:4:4 take 15 octets.

sRGB shall be sent in 4:4:4 only. BT.2020 shall be sent at 10 bits per sample only.

**High dynamic range.** A talker may send, and a listener may accept, a picture with the HLG or the PQ transfer function of ITU-R BT.2100. Such a picture shall be sent in BT.2020 at 10 bits per sample. A talker shall state the transfer function in every AVTPDU (§3). A controller should connect an HLG or PQ stream only to a listener whose transfer function control lists it (§4). A listener that accepts HLG or PQ shall apply the transfer function that the stream states. No mastering display or light level metadata is carried.

### 1.2 JPEG XS (optional)

A talker may offer, and a listener may accept, video compressed with JPEG XS. The stream shall have the following parameters:

| Parameter | Value |
|-----------|-------|
| Format | CVF (Compressed Video Format, IEEE 1722-2016 Clause 8), carrying the payload of RFC 9134 |
| Codestream | ISO/IEC 21122-1 |
| Picture | The scanning, picture sizes, frame rates, sampling and colour of §1.1 |
| Bit rate | Constant |

IEEE 1722-2016 Table 20 assigns no `format_subtype` value to JPEG XS, and Annex I has no stream format for it. Both are open in this draft (§6), together with the packets, the reservation and the presentation time of a JPEG XS stream. This section cannot be implemented until they are specified.

### 1.3 H.264 in the Main and High Profiles (optional)

A talker may offer, and a listener may accept, H.264 in the Main or the High profile. Every requirement of the Basic Video Profile for H.264 shall apply to such a stream, except its limits on profile, level, picture size, frame rate and reservation, which this section replaces. The stream shall have the following parameters:

| Parameter | Value |
|-----------|-------|
| Format | CVF, `format_subtype` H264 (IEEE 1722-2016 §8.5) |
| Profile | Main (ITU-T H.264 §A.2.2) or High (ITU-T H.264 §A.2.4) |
| Level | 6.2 or lower |
| Picture | Progressive, at any picture size and frame rate that the level allows |
| Sampling | 4:2:0, 8 bits per sample |

The level sets the largest picture (informative):

| Level | Largest pictures |
|-------|------------------|
| 4.2 | 1280 × 720 up to 120 Hz, 1920 × 1080 up to 60 Hz |
| 5.1 | 1920 × 1080 up to 120 Hz, 3840 × 2160 up to 30 Hz |
| 5.2 | 3840 × 2160 up to 60 Hz |
| 6 | 3840 × 2160 up to 120 Hz, 7680 × 4320 up to 30 Hz |
| 6.1 | 7680 × 4320 up to 60 Hz |
| 6.2 | 7680 × 4320 up to 120 Hz |

A controller should connect a Main or High profile stream only to a listener whose H.264 control lists that profile at the same level or a higher one (§4). A listener shall decode every stream of a profile and level that its control lists, and of every lower level of that profile.

A stream may contain B pictures, so pictures may arrive in an order other than the order of display. A listener shall present each picture at its presentation time.

**Reservation.** A talker shall reserve the `MaxIntervalFrames` that the bit rate of its stream needs, with a `MaxFrameSize` of at most 1500. It shall send no more AVTPDUs in each class interval than its reservation allows, and shall limit each picture to the data its reservation can carry in one frame period. The bit rate shall not exceed the maximum of the stream's level (ITU-T H.264 Table A-1).

---

## 2. Links and SR Class

A raw video stream takes the following bandwidth on the wire (informative):

| Picture size | Sampling | Bits per sample | 30 Hz | 60 Hz | 120 Hz |
|--------------|----------|-----------------|-------|-------|--------|
| 1280 × 720 | 4:2:2 | 8 | 0.47 Gb/s | 0.94 Gb/s | 1.87 Gb/s |
| 1280 × 720 | 4:4:4 | 8 | 0.70 Gb/s | 1.40 Gb/s | 2.81 Gb/s |
| 1280 × 720 | 4:2:2 | 10 | 0.59 Gb/s | 1.18 Gb/s | 2.37 Gb/s |
| 1280 × 720 | 4:4:4 | 10 | 0.88 Gb/s | 1.76 Gb/s | 3.52 Gb/s |
| 1920 × 1080 | 4:2:2 | 8 | 1.05 Gb/s | 2.11 Gb/s | 4.21 Gb/s |
| 1920 × 1080 | 4:4:4 | 8 | 1.57 Gb/s | 3.14 Gb/s | 6.28 Gb/s |
| 1920 × 1080 | 4:2:2 | 10 | 1.32 Gb/s | 2.64 Gb/s | 5.28 Gb/s |
| 1920 × 1080 | 4:4:4 | 10 | 1.96 Gb/s | 3.92 Gb/s | 7.85 Gb/s |
| 3840 × 2160 | 4:2:2 | 8 | 4.21 Gb/s | 8.42 Gb/s | 16.85 Gb/s |
| 3840 × 2160 | 4:4:4 | 8 | 6.28 Gb/s | 12.56 Gb/s | 25.12 Gb/s |
| 3840 × 2160 | 4:2:2 | 10 | 5.25 Gb/s | 10.49 Gb/s | 20.99 Gb/s |
| 3840 × 2160 | 4:4:4 | 10 | 7.85 Gb/s | 15.70 Gb/s | 31.39 Gb/s |
| 7680 × 4320 | 4:2:2 | 8 | 16.78 Gb/s | 33.55 Gb/s | 67.11 Gb/s |
| 7680 × 4320 | 4:4:4 | 8 | 25.12 Gb/s | 50.23 Gb/s | 100.46 Gb/s |
| 7680 × 4320 | 4:2:2 | 10 | 20.99 Gb/s | 41.98 Gb/s | 83.96 Gb/s |
| 7680 × 4320 | 4:4:4 | 10 | 31.39 Gb/s | 62.79 Gb/s | 125.58 Gb/s |

A talker or listener of this profile shall have at least one port of 1 Gb/s or faster. It shall send and receive each raw video stream on a port where the stream fits within the bandwidth available to the SR classes, which by default is 75% of the port's rate. Every format required at a link rate (§1.1) fits within that bandwidth in SR Class A and in SR Class B (informative).

An optional format can need a higher link rate than the required format of the same picture size and frame rate (informative). At 10 bits in 4:4:4, the largest format required at 2.5 Gb/s, 5 Gb/s, 10 Gb/s and 40 Gb/s needs a higher link rate. At 1 Gb/s, 1280 × 720 at 30 Hz in 4:4:4 at 8 bits fits in Class B and not in Class A, where its reservation is rounded up to 0.78 Gb/s.

Talkers and listeners shall support SR Class A and SR Class B for raw video. A talker should send raw video in Class A wherever the path to the listener supports it.

A raw video stream is sent line by line, so in Class A a listener can present each line within 2 ms of the time the talker sends it, and holds no more than 2 ms of video before presenting it (informative).

---

## 3. Sending a Raw Video Stream

**Packets.** A talker shall divide each line into AVTPDUs as IEEE 1722-2016 §12.2.19 specifies, with a `num_lines` of 0 and the smallest number of AVTPDUs for which the video payload does not exceed 1468 octets, as follows:

| Picture width | Sampling | Bits per sample | AVTPDUs per line | Video payload (octets) | AVTPDU size (octets) |
|---------------|----------|-----------------|------------------|------------------------|----------------------|
| 1280 | 4:2:2 | 8 | 2 | 1280 | 1312 |
| 1280 | 4:4:4 | 8 | 3 | 1280 | 1312 |
| 1280 | 4:2:2 | 10 | 3 | 1067 | 1099 |
| 1280 | 4:4:4 | 10 | 4 | 1200 | 1232 |
| 1920 | 4:2:2 | 8 | 3 | 1280 | 1312 |
| 1920 | 4:4:4 | 8 | 4 | 1440 | 1472 |
| 1920 | 4:2:2 | 10 | 4 | 1200 | 1232 |
| 1920 | 4:4:4 | 10 | 5 | 1440 | 1472 |
| 3840 | 4:2:2 | 8 | 6 | 1280 | 1312 |
| 3840 | 4:4:4 | 8 | 8 | 1440 | 1472 |
| 3840 | 4:2:2 | 10 | 7 | 1372 | 1404 |
| 3840 | 4:4:4 | 10 | 10 | 1440 | 1472 |
| 7680 | 4:2:2 | 8 | 11 | 1397 | 1429 |
| 7680 | 4:4:4 | 8 | 16 | 1440 | 1472 |
| 7680 | 4:2:2 | 10 | 14 | 1372 | 1404 |
| 7680 | 4:4:4 | 10 | 20 | 1440 | 1472 |

The same rule applies to a picture width that the table does not list. All AVTPDUs of a stream therefore have the same size. Where a line does not fill its last AVTPDU, as at widths of 1280, 3840 and 7680 in 4:2:2 at 10 bits and at a width of 7680 in 4:2:2 at 8 bits, the talker shall pad that AVTPDU after the last sample of the line, and the listener shall ignore the padding.

**Header fields.** A talker shall set the fields of each AVTPDU as IEEE 1722-2016 §12.2 specifies, with the following values:

| Field | Value |
|-------|-------|
| `active_pixels` | The picture width |
| `total_lines` | The picture height |
| `ap` | 1 |
| `f`, `i` | 0 |
| `ef` | 1 in the last AVTPDU of each frame, otherwise 0 |
| `evt` | 0 for standard dynamic range, 1 for HLG or 2 for PQ |
| `pd` | 1 where the frame rate has the 1000/1001 pull-down, otherwise 0 |
| `pixel_depth` | 1 for 8 bits or 2 for 10 bits (Table 40) |
| `pixel_format` | 3 for 4:2:2 or 4 for 4:4:4 (Table 41) |
| `frame_rate` | The value of Table 42 for the frame rate |
| `colorspace` | 2 for sRGB, 8 for BT.709 or 9 for BT.2020 (Table 43) |
| `line_number` | The line of the picture, from 1 |
| `i_seq_num` | The position of the AVTPDU in its line, from 0 |

The value of `evt` shall change only at the start of a frame. A listener that accepts neither HLG nor PQ shall ignore `evt`, and every listener shall treat a value above 2 as 0.

**Reservation.** A talker shall reserve a `MaxFrameSize` equal to the AVTPDU size of its format. Its `MaxIntervalFrames` shall be the picture height multiplied by the frame rate and by the AVTPDUs per line, divided by the number of class intervals per second (8000 for Class A, 4000 for Class B), and rounded up. A frame rate with the pull-down shall be counted at its nominal value. A talker shall send no more AVTPDUs in each class interval than its reservation allows.

At 8 bits per sample in 4:2:2, 1280 × 720 at 60 Hz therefore has a `MaxIntervalFrames` of 11 in Class A and 22 in Class B, and 7680 × 4320 at 120 Hz has 713 and 1426 (informative).

**Presentation time.** A talker shall set `tv` and the presentation time in the first AVTPDU of each line, and in no other (IEEE 1722-2016 §12.2.2). As for an audio stream, the presentation time is measured from the transfer of the samples to the MAC layer, the Ingress Time Reference Plane of IEEE 1722-2016 §4.3.3. The presentation time of a line shall be the time at which the talker transfers the line's first AVTPDU to the MAC layer, plus the stream's maximum transit time, which by default is 2 ms for Class A and 50 ms for Class B (IEEE 1722-2016 Table 3). The delay from the capture time of a line to that transfer shall be constant for the life of the stream. A listener shall present each line at its presentation time.

**Loss.** A lost AVTPDU affects part of one line. A listener shall keep its line and frame timing through a loss, and shall take the position of each AVTPDU from `line_number` and `i_seq_num`.

---

## 4. Discovery

A talker shall list each raw video format it offers among the formats of its STREAM_OUTPUT descriptor, and a listener shall list each raw video format it accepts among the formats of its STREAM_INPUT descriptor, using the raw video stream format of IEEE 1722-2016 Annex I.2.9. The stream format carries the picture size, the frame rate, the sampling, the sample size and the colour space, so a listener can advertise each format it accepts.

**Entity model.** The entity model of the Basic Video Profile (its §5) applies to every stream of this profile, with the following additions:

| Format | Addition |
|--------|----------|
| Raw video | The RVF cluster of the Basic Video Profile, with the colour space values below |
| H.264 in the Main or High profile | The H264 cluster of the Basic Video Profile, with the picture size set by SET_VIDEO_FORMAT and the frame rate by SET_SAMPLING_RATE. The profile and level are stated in the H.264 control below |

The `path_latency` of a raw video cluster on a talker shall be the constant delay from the capture time of a line to the transfer of its first AVTPDU to the MAC layer (§3), in nanoseconds.

The `current_color_space` of a raw video cluster shall be YUV422_PACKED for 4:2:2, YUV444_PACKED for 4:4:4 in BT.709 or BT.2020, and RGB_PACKED for sRGB (IEEE 1722.1-2021 Table 7-139). The same values shall be used at 10 bits per sample, for which the table has no value.

**Transfer function control.** The raw video stream format has no field for the transfer function. A talker that can send HLG or PQ, and a listener that accepts either, shall therefore have a CONTROL descriptor (IEEE 1722.1-2021 §7.2.22) of a control type defined by this profile, taken from the control-type pool of the AVB Lite Profile's MA-S:

| Field | Value |
|-------|-------|
| `control_type` | `0x8C1F6436C1000003`, on the wire `8C 1F 64 36 C1 00 00 03` |
| `control_value_type` | CONTROL_SELECTOR_UINT8 (IEEE 1722.1-2021 §7.3.6.2) |
| Options | 0 for standard dynamic range, 1 for HLG, 2 for PQ |
| `signal_type`, `signal_index` | STREAM_OUTPUT or STREAM_INPUT, and the index of the raw video stream |

On a talker, the options shall be the transfer functions it can send, and the current value shall be the one it sends. The control may be read-only where the source fixes the transfer function. On a listener, the options shall be the transfer functions it accepts, the current value shall be the one of the stream it receives, and the control shall be read-only. The entity shall send an unsolicited notification whenever the current value changes. A device without this control sends and accepts standard dynamic range only.

**H.264 control.** The H.264 stream format has no field for the profile or the level. A talker that can send the Main or the High profile, and a listener that accepts either, shall therefore have a CONTROL descriptor of a second control type defined by this profile:

| Field | Value |
|-------|-------|
| `control_type` | `0x8C1F6436C1000004`, on the wire `8C 1F 64 36 C1 00 00 04` |
| `control_value_type` | CONTROL_SELECTOR_UINT16 (IEEE 1722.1-2021 §7.3.6.2) |
| Options | The `profile_idc` of the profile in the upper octet and the `level_idc` of the level in the lower octet, for example `0x6433` for the High profile at level 5.1 |
| `signal_type`, `signal_index` | STREAM_OUTPUT or STREAM_INPUT, and the index of the H.264 stream |

On a talker, the options shall be the profiles and levels it can send, and the current value shall be the one it sends. On a listener, the options shall be each profile it decodes at the highest level it decodes, the current value shall be the highest of them, and the control shall be read-only. A device without this control sends and accepts the Constrained Baseline profile of the Basic Video Profile only.

---

## 5. Bridging to RTP

This profile specifies no RTP or IP transport. Its formats are chosen so that a bridge between AVTP and RTP can move a stream from one to the other without decoding the video, as follows (informative):

| Format of this profile | RTP counterpart |
|------------------------|-----------------|
| Raw video in RVF | SMPTE ST 2110-20, which uses RFC 4175 |
| JPEG XS in CVF | SMPTE ST 2110-22, with RFC 9134 |
| H.264 in CVF (Basic Video Profile and §1.3) | RFC 6184 |
| MJPEG in CVF (Basic Video Profile) | RFC 2435 |
| Audio in AAF at 48 kHz | SMPTE ST 2110-30 |

The following requirements make such a bridge possible:

- **Sample order.** Raw video has the sample order and packing of RFC 4175 (§1.1), so a bridge copies the samples of each line unchanged.
- **Picture sizes and frame rates.** The RTP counterpart can describe every format that §1.1 lists. An optional format that §1.1 does not list may have no counterpart.
- **Presentation time.** Capture time is as the Basic Video Profile defines it, and for raw video applies to each line. In every stream of this profile, the presentation time shall be a constant amount later than the capture time for the life of the stream: the constant delay to the MAC layer plus the stream's maximum transit time for raw video (§3), and the constant offset of the Basic Video Profile for MJPEG and H.264. A bridge subtracts the stream's maximum transit time and the `path_latency` of the talker's cluster (§4) to recover the capture time that an RTP timestamp carries.
- **Transfer function.** Every AVTPDU states the transfer function (§3), which a bridge copies to the stream description of SMPTE ST 2110-20.
- **Audio.** Sound that accompanies a picture is sent at 48 kHz, the rate that SMPTE ST 2110-30 requires.

The bridge itself, including its clocks and its control on the RTP side, is outside this profile.

---

## 6. Draft Notes (informative)

The following points are open in this draft:

- **Structure.** The Basic Video Profile specifies raw video in 4:2:2 at 8 bits, with separate tables for talkers and listeners and a column for compressed video. The packet, header, reservation and presentation time rules of §3 repeat those of the Basic Video Profile for its format, and the link rate table of §1.1 has no column for compressed video and no table for talkers. Both are to be aligned.
- **Required raw video formats.** The required formats follow the link rate (§1.1). It is open whether a listener with a small display, such as a 1080p monitor on a link of 10 Gb/s, has to accept 2160p. It is also open whether a talker built for 2160p has to offer 720p at 30 Hz, which allows it to reach a listener on a link of 1 Gb/s. A talker with an sRGB source has to convert the picture to BT.709 in 4:2:2 for that format.
- **High dynamic range.** RVF has no field for the transfer function, so this draft states it in `evt`, which IEEE 1722-2016 §12.2.8 leaves to upper-level protocols, and advertises it in a CONTROL of its own type (§4). It is open whether `evt` is the right field, and whether a talker may send HLG to a listener that does not list it, since a standard dynamic range display shows HLG acceptably. The mastering display and light level metadata of PQ, HDR10+ and Dolby Vision are not carried. Samples of 12 bits are not covered.
- **Link speed.** The required formats assume that the SR classes may use 75% of a port. 1280 × 720 at 30 Hz in 4:4:4 fits a port of 1 Gb/s in Class B and not in Class A, so only 4:2:2 is required at 1 Gb/s. The smallest raw video format of this profile, 1280 × 720 at 24 Hz in 4:2:2 at 8 bits, takes 0.37 Gb/s, so at 100 Mb/s only the 320 × 240 picture of the Basic Video Profile is required. It is open whether 2160p at 120 Hz, which needs 25 Gb/s to 50 Gb/s, and 4320p, which needs 40 Gb/s to 200 Gb/s, belong in this profile uncompressed or only as JPEG XS.
- **JPEG XS.** IEEE 1722-2016 Table 20 has `format_subtype` values for MJPEG, H.264 and JPEG 2000 only. It is open whether a later revision of IEEE 1722 assigns one to JPEG XS. The JPEG XS profile, level and sublevel, the bit rates, the packetization mode of RFC 9134, the reservation and the presentation time are not specified.
- **SR Class A.** Class A is required for raw video. It shortens the delay of a stream that is sent line by line and the time a listener holds the video (§2). Class B remains required for paths that do not support Class A. It is open how a talker learns which class a path supports, and whether a talker implemented in software can pace its AVTPDUs over the class interval of 125 µs.
- **Media clock.** It is open whether a listener that drives a display recovers its line clock from the stream's presentation times alone, or from a CRF stream of type CRF_VIDEO_LINE (IEEE 1722-2016 Table 26).
- **Entity model.** IEEE 1722.1-2021 Table 7-139 has no colour space value for samples of 10 bits, so §4 uses the values for 8 bits. Table 7-30 has no cluster format for JPEG XS.
- **Raw video packing.** IEEE 1722-2016 Clause 12 leaves open the order of the components and the packing of the samples, which §1.1 takes from RFC 4175. RFC 4175 does not state the bit order of a sample, so §1.1 specifies the most significant bit first. IEEE 1722-2016 §12.2.19 lets an AVTPDU end in the middle of a pixel or of a 10-bit sample, so a bridge to RTP has to divide those lines again.
- **Connector data.** The HDMI InfoFrames and the ancillary data of SDI are not carried.
- **Bridge role.** It is open whether a bridge between AVTP and RTP is specified in this profile or in a profile of its own.
- **H.264.** The bit rate of a Main or High profile stream is limited only by its level, which allows up to 300 Mb/s at level 5.1 and more at the levels above it. It is open whether this profile sets a lower limit. IEEE 1722.1-2021 provides no way for a listener to request an IDR picture.
- **H.265 and AV1.** Neither is in this draft. IEEE 1722-2016 Table 20 assigns no `format_subtype` value to either. It is open whether the 2025 revision of IEEE 1722 does, and whether either becomes an option of this profile once it can be carried. H.265 is licensed through more than one patent pool, and AV1 is offered without royalty by the Alliance for Open Media.
- **Other additions.** SDI in SVF and interlaced video are not in this draft.

---

## 7. Conformance

In the Status column, M is mandatory, R is recommended and O is optional.

| ID | Requirement | Status | Reference |
|----|-------------|--------|-----------|
| | **Talker and listener** | | |
| EV-01 | Meets every requirement of the Basic Video Profile | M | §1 |
| EV-02 | Carries the sound that accompanies the picture in a separate Basic Audio stream at 48 kHz | M | §1 |
| EV-03 | Carries raw video as RVF: the active picture only, progressive, without content protection | M | §1.1 |
| EV-04 | Orders and packs the samples of each line as RFC 4175 §4.3 specifies, a sample of 8 bits in one octet and samples of 10 bits without padding | M | §1.1 |
| EV-05 | Has a port of 1 Gb/s or faster, and sends and receives each raw video stream on a port where it fits within the bandwidth available to the SR classes | M | §2 |
| EV-06 | Supports SR Class B for raw video | M | §2 |
| EV-07 | Supports SR Class A for raw video | M | §2 |
| | **Talker** | | |
| EV-08 | On each port whose link operates at 1 Gb/s or faster, offers raw video at 1280 × 720 at a frame rate of 30 Hz or below, in 4:2:2 at 8 bits per sample, in BT.709, in standard dynamic range | M | §1.1 |
| EV-10 | Sends sRGB in 4:4:4 only and BT.2020 at 10 bits only, and sends no pixel depth, pixel format or colour space that IEEE 1722-2016 defines other than those of §1.1 | M | §1.1 |
| EV-11 | Divides each line into the AVTPDUs of §3, all of the same size, with a `num_lines` of 0, and pads the last AVTPDU of a line that does not fill it | M | §3 |
| EV-12 | Sets the header fields of each AVTPDU to the values of §3 | M | §3 |
| EV-13 | Reserves the `MaxFrameSize` and `MaxIntervalFrames` of its format and class, and sends no more AVTPDUs in each class interval than it reserved | M | §3 |
| EV-14 | Sets `tv` and the presentation time in the first AVTPDU of each line only, to the time it transfers that AVTPDU to the MAC layer plus the stream's maximum transit time, with a constant delay from the capture time of the line to that transfer | M | §3 |
| EV-32 | Sets the colour space of §4 and the `path_latency` of §4 in the RVF cluster of its raw video stream | M | §4 |
| EV-15 | Lists each raw video format it offers among the formats of its STREAM_OUTPUT descriptor | M | §4 |
| EV-26 | On each port, offers the largest picture size and the highest frame rate of its source that §1.1 requires for the port's link rate | R | §1.1 |
| EV-16 | Keeps the presentation time of every stream a constant amount later than its capture time for the life of the stream | M | §5 |
| | **Listener** | | |
| EV-17 | On each port that carries video streams, accepts every picture size and frame rate that §1.1 requires for the port's link rate, at 8 bits per sample, in standard dynamic range: in 4:2:2 in BT.709 at 1 Gb/s, and in both samplings, in sRGB and in BT.709, at 2.5 Gb/s or faster | M | §1.1 |
| EV-18 | Ignores the padding of an AVTPDU, treats an `evt` above 2 as 0, and ignores `evt` where it accepts neither HLG nor PQ | M | §3 |
| EV-19 | Presents each line at its presentation time | M | §3 |
| EV-20 | Keeps its line and frame timing through a lost AVTPDU | M | §3 |
| EV-33 | Ignores a stream in a format that it does not list, and continues to operate | M | §1.1 |
| EV-21 | Lists each raw video format it accepts among the formats of its STREAM_INPUT descriptor | M | §4 |
| | **Device that offers or accepts JPEG XS** | | |
| EV-22 | Carries the ISO/IEC 21122-1 codestream in CVF with the payload of RFC 9134, at a constant bit rate, in the picture formats of §1.1 | M | §1.2 |
| | **Device that sends or accepts HLG or PQ** | | |
| EV-23 | As a talker, sends HLG or PQ only in BT.2020 at 10 bits per sample, and sets `evt` to 1 or 2 in every AVTPDU, changing it only at the start of a frame | M | §1.1, §3 |
| EV-24 | As a listener, applies the transfer function that `evt` states | M | §1.1 |
| EV-25 | Has a transfer function CONTROL of type `0x8C1F6436C1000003` for its raw video stream, whose options are the transfer functions it sends or accepts and whose current value is the one in use, and sends an unsolicited notification when that value changes | M | §4 |
| | **Device that offers or accepts H.264 in the Main or High profile** | | |
| EV-27 | Carries the Main or the High profile up to level 6.2, in 4:2:0 at 8 bits per sample, at picture sizes and frame rates that the level allows, and meets every other requirement of the Basic Video Profile for H.264 | M | §1.3 |
| EV-29 | As a talker, reserves the `MaxIntervalFrames` its bit rate needs, sends no more AVTPDUs in each class interval than it reserved, limits each picture to the data its reservation can carry in one frame period, and keeps the bit rate within the maximum of its level | M | §1.3 |
| EV-30 | As a listener, decodes every stream of a profile and level that its H.264 control lists and of every lower level of that profile, and presents each picture at its presentation time | M | §1.3 |
| EV-31 | Has an H.264 CONTROL of type `0x8C1F6436C1000004` for its H.264 stream, whose options are the profiles and levels it sends or decodes | M | §4 |
