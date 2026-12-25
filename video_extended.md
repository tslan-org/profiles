# Extended Video Profile

This tsLAN profile specifies the extended requirements for video streaming compatibility: raw video beyond that of the Basic Video Profile, up to 4320p at 120 frames per second, with more samplings, sample sizes, colour spaces and transfer functions. All requirements of the Basic Video Profile apply, with the following additions.

Version: 1.0-draft

---

## 1. Stream Formats

The formats of the Basic Video Profile apply unchanged. This profile adds further raw video formats, which every talker and listener shall support at the picture sizes and frame rates of §2, and two further compressed formats: H.264 in the Main or High profile, which talkers should offer, and JPEG XS, which is optional.

| Format | Kind | Talkers | Listeners | Specified in |
|--------|------|---------|-----------|--------------|
| Raw video | Uncompressed | Shall offer | Shall accept | Basic Video Profile, and §1.1 for further samplings, sample sizes, colour spaces and transfer functions |
| MJPEG | Compressed | Shall offer | Shall accept | Basic Video Profile |
| H.264 in the Constrained Baseline profile | Compressed | Should offer | May accept | Basic Video Profile |
| H.264 in the Main or High profile | Compressed | Should offer | May accept | §1.2 |
| JPEG XS | Compressed | May offer | May accept | §1.3 |

Sound that accompanies the picture at its source shall be carried in a separate stream with capture times measured as the Basic Video Profile requires, and a device that sends or receives such sound shall meet the Extended Audio Profile for it. The device supports every format which that profile requires, and a stream may use any of them: it need not be sent at the highest sample rate.

### 1.1 Raw Video

Raw video is as the Basic Video Profile specifies it (its §1.1), with the following further parameters:

| Parameter | Value |
|-----------|-------|
| Sampling | 4:4:4 or 4:2:2, 8 or 10 bits per sample |
| Colour | sRGB, BT.709 or BT.2020 |
| Transfer function | Standard dynamic range, HLG or PQ |

The picture may come from or go to an HDMI connector, a DisplayPort connector, an SDI connector or an image sensor. The sound and the control data of the connector shall not be carried.

Within each line, the samples shall have the order and packing of RFC 4175 §4.3, of which the Basic Video Profile specifies the first row at 8 bits:

| Sampling | Order of the samples |
|----------|----------------------|
| 4:2:2, BT.709 or BT.2020 | Cb, Y0, Cr, Y1 for each pair of pixels |
| 4:4:4, BT.709 or BT.2020 | Cb, Y, Cr for each pixel |
| 4:4:4, sRGB | R, G, B for each pixel |

A sample of 8 bits shall occupy one octet. Samples of 10 bits shall follow one another without padding, the most significant bit first, so that two pixels of 4:2:2 take 5 octets and four pixels of 4:4:4 take 15 octets.

sRGB shall be sent in 4:4:4 only. BT.2020 shall be sent at 10 bits per sample only.

A talker shall not send a pixel depth, pixel format or colour space that IEEE 1722-2016 Tables 40, 41 and 43 define and this section does not list, because no sample order or packing is specified for them.

For a listener, samples of 10 bits, BT.2020, HLG and PQ are optional. A listener lists each optional format it accepts among its stream formats (§5).

**High dynamic range.** A talker may send, and a listener may accept, a picture with the HLG or the PQ transfer function of ITU-R BT.2100. Such a picture shall be sent in BT.2020 at 10 bits per sample. A talker shall state the transfer function in every AVTPDU (§4). A controller should connect an HLG or PQ stream only to a listener whose transfer function control lists it (§5). A listener that accepts HLG or PQ shall apply the transfer function that the stream states. No mastering display or light level metadata is carried.

### 1.2 H.264 in the Main and High Profiles

A talker should offer, and a listener may accept, H.264 in the Main or the High profile. Until JPEG XS can be carried (§1.3), it is the one compressed format that carries pictures above 2160p at 30 Hz. Every requirement of the Basic Video Profile for H.264 shall apply to such a stream, except its limits on profile, level, picture size, frame rate and reservation, which this section replaces. The stream shall have the following parameters:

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
| 4.2 | 720p up to 120 Hz, 1080p up to 60 Hz |
| 5.1 | 1080p up to 120 Hz, 2160p up to 30 Hz |
| 5.2 | 2160p up to 60 Hz |
| 6 | 2160p up to 120 Hz, 4320p up to 30 Hz |
| 6.1 | 4320p up to 60 Hz |
| 6.2 | 4320p up to 120 Hz |

A controller should connect a Main or High profile stream only to a listener whose H.264 control lists that profile at the same level or a higher one (§5). A listener shall decode every stream of a profile and level that its control lists, and of every lower level of that profile.

A stream may contain B pictures, so pictures may arrive in an order other than the order of display. A talker should send no B pictures, because a listener has to hold pictures back to put them in order, which delays every picture. A listener shall present each picture at its presentation time.

**Reservation.** A talker shall reserve the `MaxIntervalFrames` that the highest bit rate it is set to send needs, with a `MaxFrameSize` of at most 1500, and should reserve no more than that. It shall send no more AVTPDUs in each class interval than its reservation allows, and shall limit each picture to the data its reservation can carry in one frame period. The bit rate shall not exceed the maximum of the stream's profile and level (ITU-T H.264 Table A-1). An AVTP stream carries every NAL unit, so both bit rates count every NAL unit, and the maximum is the one that ITU-T H.264 derives with `cpbBrNalFactor`. At level 5.1 it is 288 Mb/s for the Main profile and 360 Mb/s for the High profile.

The limits that the Basic Video Profile sets on `MaxIntervalFrames` (its §4) shall apply at every profile and level. They are the limit for the link rate of a port, and the limit of 1 for a stream at 720p or smaller at up to 30 frames per second. At 2.5 Gb/s or faster the limit for the link rate is 8, which carries about 375 Mb/s of H.264. A stream at level 6.1 or 6.2 therefore cannot use the whole bit rate of its level.

### 1.3 JPEG XS (optional)

A talker may offer, and a listener may accept, video compressed with JPEG XS. The stream shall have the following parameters:

| Parameter | Value |
|-----------|-------|
| Format | CVF (Compressed Video Format, IEEE 1722-2016 Clause 8), carrying the payload of RFC 9134 |
| Codestream | ISO/IEC 21122-1 |
| Picture | Progressive, at the picture sizes and frame rates of §2, with the sampling and colour of §1.1 |
| Bit rate | Constant |

IEEE 1722-2016 Table 20 assigns no `format_subtype` value to JPEG XS, and Annex I has no stream format for it. Both are open in this draft (§7), together with the packets, the reservation and the presentation time of a JPEG XS stream. This section cannot be implemented until they are specified.

---

## 2. Picture Sizes and Link Rates

This profile names one picture size in addition to those of the Basic Video Profile:

| Picture size | Width × height |
|--------------|----------------|
| 4320p | 7680 × 4320 |

The tables of this section continue those of the Basic Video Profile (its §2) and are read in the same way: a listener accepts every named picture size up to the one in an entry, and the rules of that profile for the link rate of a port apply. In raw video, a listener shall accept each of those picture sizes at each of 24, 25, 30, 50, 60, 100 and 120 Hz, without the pull-down, that is no higher than the frame rate of the entry.

**Listeners.** On each port that carries video streams, a listener shall accept:

| Link rate of the port | Compressed video up to | Raw video up to |
|-----------------------|------------------------|-----------------|
| 100 Mb/s | As the Basic Video Profile | As the Basic Video Profile |
| 1 Gb/s | As the Basic Video Profile | As the Basic Video Profile |
| 2.5 Gb/s | As the Basic Video Profile | 1080p at 30 Hz, and 720p at 60 Hz |
| 5 Gb/s | As the Basic Video Profile | 1080p at 60 Hz, and 720p at 120 Hz |
| 10 Gb/s | As the Basic Video Profile | 2160p at 30 Hz, and 1080p at 120 Hz |
| 25 Gb/s | As the Basic Video Profile | 2160p at 60 Hz, and 1080p at 120 Hz |
| 40 Gb/s | As the Basic Video Profile | 4320p at 30 Hz, and 2160p at 120 Hz |
| 100 Gb/s | As the Basic Video Profile | 4320p at 60 Hz, and 2160p at 120 Hz |
| 200 Gb/s or faster | As the Basic Video Profile | 4320p at 120 Hz |

A listener shall accept the raw video of its row at 8 bits per sample, in standard dynamic range. At 1 Gb/s it shall accept it in 4:2:2 in BT.709, as the Basic Video Profile requires. At 2.5 Gb/s or faster it shall accept it in both samplings, in sRGB and in BT.709.

These requirements come to 72 raw video formats at 10 Gb/s and 105 at 200 Gb/s. One STREAM_INPUT descriptor holds 46, so such a listener divides its formats among several STREAM_INPUTs as §5 of the Basic Video Profile specifies (informative).

This profile requires no compressed video beyond that of the Basic Video Profile, at any link rate. A listener that accepts a larger picture or a higher frame rate in a compressed format states it: in its H.264 control for the Main or High profile (§5), and in its VIDEO_CLUSTER descriptor as the Basic Video Profile specifies.

**Talkers.** On each port that carries video streams, a talker shall offer at least:

| Link rate of the port | Compressed video | Raw video |
|-----------------------|------------------|-----------|
| 100 Mb/s | As the Basic Video Profile | As the Basic Video Profile |
| 1 Gb/s or faster | As the Basic Video Profile | 720p at 30 Hz |

A talker shall offer the raw video of its row at 24, 25 or 30 Hz without the pull-down, in 4:2:2 at 8 bits per sample, in BT.709, in standard dynamic range, so a talker and a listener whose links both operate at 1 Gb/s or faster share this format. On each port, a talker should also offer the largest picture size and the highest frame rate of its source that the listener table has for that port's link rate. Every other format is optional for a talker.

These requirements are a minimum, as in the Basic Video Profile. A talker may offer, and a listener may accept, any other picture size, such as 2560 × 1440, and any other frame rate that has a value in IEEE 1722-2016 Table 42.

---

## 3. Links and SR Class

A raw video stream at 8 bits per sample takes the following bandwidth on the wire (informative):

| Picture size | Sampling | Bits per sample | 30 Hz | 60 Hz | 120 Hz |
|--------------|----------|-----------------|-------|-------|--------|
| 1280 × 720 | 4:2:2 | 8 | 0.47 Gb/s | 0.94 Gb/s | 1.87 Gb/s |
| 1280 × 720 | 4:4:4 | 8 | 0.70 Gb/s | 1.40 Gb/s | 2.81 Gb/s |
| 1920 × 1080 | 4:2:2 | 8 | 1.05 Gb/s | 2.11 Gb/s | 4.21 Gb/s |
| 1920 × 1080 | 4:4:4 | 8 | 1.57 Gb/s | 3.14 Gb/s | 6.28 Gb/s |
| 3840 × 2160 | 4:2:2 | 8 | 4.21 Gb/s | 8.42 Gb/s | 16.85 Gb/s |
| 3840 × 2160 | 4:4:4 | 8 | 6.28 Gb/s | 12.56 Gb/s | 25.12 Gb/s |
| 7680 × 4320 | 4:2:2 | 8 | 16.78 Gb/s | 33.55 Gb/s | 67.11 Gb/s |
| 7680 × 4320 | 4:4:4 | 8 | 25.12 Gb/s | 50.23 Gb/s | 100.46 Gb/s |

A talker or listener of this profile shall have at least one port of 1 Gb/s or faster. It shall send and receive each raw video stream on a port where the stream fits within the bandwidth available to the SR classes, which by default is 75% of the port's rate.

Every raw video format required at a link rate (§2) fits within that bandwidth in SR Class A and in SR Class B (informative).

An optional format can need a higher link rate than the required format of the same picture size and frame rate (informative). At 10 bits in 4:4:4, the largest format required at 2.5 Gb/s, 5 Gb/s, 10 Gb/s and 40 Gb/s needs a higher link rate. At 1 Gb/s, 1280 × 720 at 30 Hz in 4:4:4 at 8 bits fits in Class B and not in Class A, where its reservation is rounded up to 0.78 Gb/s.

Talkers and listeners shall support SR Class A for raw video, in addition to the SR Class B that the Basic Video Profile requires. A talker should send raw video in Class A wherever the path to the listener supports it.

---

## 4. Sending a Raw Video Stream

The rules of the Basic Video Profile for sending raw video (its §4.1) apply to every raw video stream of this profile: the packets, the header fields, the reservation, the presentation time and the handling of loss. This section adds the values for the formats of §1.1 and §2.

**Packets.** The rule of the Basic Video Profile gives the following AVTPDUs for the formats of this profile:

| Picture width | Sampling | Bits per sample | AVTPDUs per line | Video payload (octets) | AVTPDU size (octets) |
|---------------|----------|-----------------|------------------|------------------------|----------------------|
| 1280 | 4:4:4 | 8 | 3 | 1280 | 1312 |
| 1280 | 4:2:2 | 10 | 3 | 1067 | 1099 |
| 1280 | 4:4:4 | 10 | 4 | 1200 | 1232 |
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

Where a line does not fill its last AVTPDU, as at widths of 1280, 3840 and 7680 in 4:2:2 at 10 bits and at a width of 7680 in 4:2:2 at 8 bits, the talker pads it as the Basic Video Profile specifies.

**Header fields.** A talker shall set the following fields to the values of its format:

| Field | Value |
|-------|-------|
| `evt` | 0 for standard dynamic range, 1 for HLG or 2 for PQ |
| `pixel_depth` | 1 for 8 bits or 2 for 10 bits (IEEE 1722-2016 Table 40) |
| `pixel_format` | 3 for 4:2:2 or 4 for 4:4:4 (Table 41) |
| `colorspace` | 2 for sRGB, 8 for BT.709 or 9 for BT.2020 (Table 43) |

The value of `evt` shall change only at the start of a frame. A listener that accepts neither HLG nor PQ shall ignore `evt`, and every listener shall treat a value above 2 as 0.

---

## 5. Discovery

A talker and a listener list each raw video format of this profile among their stream formats as the Basic Video Profile specifies (its §5). The raw video stream format carries the sampling, the sample size and the colour space, so a listener advertises each one it accepts.

**Entity model.** The entity model of the Basic Video Profile (its §5) applies to every stream of this profile, with the following additions:

| Format | Addition |
|--------|----------|
| Raw video | The RVF cluster of the Basic Video Profile, with the colour space values below |
| H.264 in the Main or High profile | The H264 cluster of the Basic Video Profile, with the picture size set by SET_VIDEO_FORMAT and the frame rate by SET_SAMPLING_RATE. The profile and level are stated in the H.264 control below |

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

On a talker, the options shall be the profiles and levels it can send, and the current value shall be the one it sends. On a listener, the options shall be each profile it decodes at the highest level it decodes, the current value shall be the option with the greatest numeric value, and the control shall be read-only. A device without this control sends and accepts the Constrained Baseline profile of the Basic Video Profile only.

---

## 6. Bridging to RTP

This profile specifies no RTP or IP transport. Its formats are chosen so that a bridge between AVTP and RTP can move a stream from one to the other without decoding the video, as follows (informative):

| Format of this profile | RTP counterpart |
|------------------------|-----------------|
| Raw video in RVF | SMPTE ST 2110-20, which uses RFC 4175 |
| JPEG XS in CVF | SMPTE ST 2110-22, with RFC 9134 |
| H.264 in CVF (Basic Video Profile and §1.2) | RFC 6184 |
| MJPEG in CVF (Basic Video Profile) | RFC 2435 |
| Audio in AAF | SMPTE ST 2110-30 |

The following requirements make such a bridge possible:

- **Sample order.** Raw video has the sample order and packing of RFC 4175 (§1.1), so a bridge copies the samples of each line unchanged.
- **Picture sizes and frame rates.** The RTP counterpart can describe every format of §1.1 and §2. An optional format that they do not list may have no counterpart.
- **Presentation time.** Capture time is as the Basic Video Profile defines it, and for raw video applies to each line. In every stream of this profile, the presentation time shall be a constant amount later than the capture time for the life of the stream: the constant delay to the MAC layer plus the stream's maximum transit time for raw video, and the constant offset of the Basic Video Profile for MJPEG and H.264. A bridge subtracts the stream's maximum transit time and the `path_latency` of the talker's cluster to recover the capture time that an RTP timestamp carries.
- **Transfer function.** Every AVTPDU states the transfer function (§4), which a bridge copies to the stream description of SMPTE ST 2110-20.
- **Audio.** Sound that accompanies a picture can be sent at 48 kHz, the rate that SMPTE ST 2110-30 requires.

The bridge itself, including its clocks and its control on the RTP side, is outside this profile.

---

## 7. Draft Notes (informative)

The following points are open in this draft:

- **Required raw video formats.** The required formats follow the link rate (§2). It is open whether a listener with a small display, such as a 1080p monitor on a link of 10 Gb/s, has to accept 2160p. It is also open whether a talker built for 2160p has to offer 720p at 30 Hz, which allows it to reach a listener on a link of 1 Gb/s. A talker with an sRGB source has to convert the picture to BT.709 in 4:2:2 for that format.
- **High dynamic range.** RVF has no field for the transfer function, so this draft states it in `evt`, which IEEE 1722-2016 §12.2.8 leaves to upper-level protocols, and advertises it in a CONTROL of its own type (§5). It is open whether `evt` is the right field, and whether a talker may send HLG to a listener that does not list it, since a standard dynamic range display shows HLG acceptably. The mastering display and light level metadata of PQ, HDR10+ and Dolby Vision are not carried. Samples of 12 bits are not covered.
- **Link speed.** The required formats assume that the SR classes may use 75% of a port. 1280 × 720 at 30 Hz in 4:4:4 fits a port of 1 Gb/s in Class B and not in Class A, so only 4:2:2 is required at 1 Gb/s. The smallest raw video format of this profile, 1280 × 720 at 24 Hz in 4:2:2 at 8 bits, takes 0.37 Gb/s, so at 100 Mb/s only the 320 × 240 picture of the Basic Video Profile is required. It is open whether 2160p at 120 Hz, which needs 25 Gb/s to 50 Gb/s, and 4320p, which needs 40 Gb/s to 200 Gb/s, belong in this profile uncompressed or only as JPEG XS.
- **JPEG XS.** IEEE 1722-2016 Table 20 has `format_subtype` values for MJPEG, H.264 and JPEG 2000 only. It is open whether a later revision of IEEE 1722 assigns one to JPEG XS. The JPEG XS profile, level and sublevel, the bit rates, the packetization mode of RFC 9134, the reservation and the presentation time are not specified.
- **SR Class A.** Class A is required for raw video. It shortens the delay of a stream that is sent line by line and the time a listener holds the video. Class B remains required for paths that do not support Class A. It is open how a talker learns which class a path supports, and whether a talker implemented in software can pace its AVTPDUs over the class interval of 125 µs.
- **Media clock.** It is open whether a listener that drives a display recovers its line clock from the stream's presentation times alone, or from a CRF stream of type CRF_VIDEO_LINE (IEEE 1722-2016 Table 26).
- **Entity model.** IEEE 1722.1-2021 Table 7-139 has no colour space value for samples of 10 bits, so §5 uses the values for 8 bits. Table 7-30 has no cluster format for JPEG XS.
- **Raw video packing.** IEEE 1722-2016 Clause 12 leaves open the order of the components and the packing of the samples, which §1.1 takes from RFC 4175. RFC 4175 does not state the bit order of a sample, so §1.1 specifies the most significant bit first. IEEE 1722-2016 §12.2.19 lets an AVTPDU end in the middle of a pixel or of a 10-bit sample, so a bridge to RTP has to divide those lines again.
- **Connector data.** The HDMI InfoFrames and the ancillary data of SDI are not carried.
- **Bridge role.** It is open whether a bridge between AVTP and RTP is specified in this profile or in a profile of its own.
- **H.264.** IEEE 1722.1-2021 provides no way for a listener to request an IDR picture.
- **H.265 and AV1.** Neither is in this draft. IEEE 1722-2016 Table 20 assigns no `format_subtype` value to either. It is open whether the 2025 revision of IEEE 1722 does, and whether either becomes an option of this profile once it can be carried. H.265 is licensed through more than one patent pool, and AV1 is offered without royalty by the Alliance for Open Media.
- **Other additions.** SDI in SVF and interlaced video are not in this draft.

---

## 8. Conformance

In the Status column, M is mandatory, R is recommended and O is optional.

| ID | Requirement | Status | Reference |
|----|-------------|--------|-----------|
| | **Talker and listener** | | |
| EV-01 | Meets every requirement of the Basic Video Profile | M | §1 |
| EV-02 | Carries the sound that accompanies the picture in a separate stream, and meets the Extended Audio Profile for it | M | §1 |
| EV-04 | Orders and packs the samples of each line as RFC 4175 §4.3 specifies in every sampling of §1.1, a sample of 8 bits in one octet and samples of 10 bits without padding | M | §1.1 |
| EV-05 | Has a port of 1 Gb/s or faster, and sends and receives each raw video stream on a port where it fits within the bandwidth available to the SR classes | M | §3 |
| EV-07 | Supports SR Class A for raw video | M | §3 |
| | **Talker** | | |
| EV-08 | On each port whose link operates at 1 Gb/s or faster, offers raw video at 720p at 24, 25 or 30 Hz without the pull-down, in 4:2:2 at 8 bits per sample, in BT.709, in standard dynamic range | M | §2 |
| EV-10 | Sends sRGB in 4:4:4 only and BT.2020 at 10 bits only, and sends no pixel depth, pixel format or colour space that IEEE 1722-2016 defines other than those of §1.1 | M | §1.1 |
| EV-12 | Sets `evt`, `pixel_depth`, `pixel_format` and `colorspace` in each AVTPDU to the values of §4 for its format | M | §4 |
| EV-26 | On each port, offers the largest picture size and the highest frame rate of its source that the listener table of §2 has for the port's link rate | R | §2 |
| EV-32 | Sets the colour space of §5 in the RVF cluster of its raw video stream | M | §5 |
| EV-36 | Offers H.264 in the Main or High profile | R | §1.2 |
| | **Listener** | | |
| EV-17 | On each port that carries video streams, accepts raw video at every named picture size up to those of §2 for the port's link rate, at each of 24, 25, 30, 50, 60, 100 and 120 Hz up to the frame rate of the entry, at 8 bits per sample, in standard dynamic range, and at 2.5 Gb/s or faster in both samplings, in sRGB and in BT.709 | M | §2 |
| EV-18 | Treats an `evt` above 2 as 0, and ignores `evt` where it accepts neither HLG nor PQ | M | §4 |
| | **Device that offers or accepts JPEG XS** | | |
| EV-22 | Carries the ISO/IEC 21122-1 codestream in CVF with the payload of RFC 9134, at a constant bit rate, at the picture sizes and frame rates of §2 with the sampling and colour of §1.1 | M | §1.3 |
| | **Device that sends or accepts HLG or PQ** | | |
| EV-23 | As a talker, sends HLG or PQ only in BT.2020 at 10 bits per sample, and sets `evt` to 1 or 2 in every AVTPDU, changing it only at the start of a frame | M | §1.1, §4 |
| EV-24 | As a listener, applies the transfer function that `evt` states | M | §1.1 |
| EV-25 | Has a transfer function CONTROL of type `0x8C1F6436C1000003` for its raw video stream, whose options are the transfer functions it sends or accepts and whose current value is the one in use, and sends an unsolicited notification when that value changes | M | §5 |
| | **Device that offers or accepts H.264 in the Main or High profile** | | |
| EV-27 | Carries the Main or the High profile up to level 6.2, in 4:2:0 at 8 bits per sample, at picture sizes and frame rates that the level allows, and meets every other requirement of the Basic Video Profile for H.264 | M | §1.2 |
| EV-29 | As a talker, reserves the `MaxIntervalFrames` that its highest bit rate needs, sends no more AVTPDUs in each class interval than it reserved, limits each picture to the data its reservation can carry in one frame period, and keeps the bit rate, counted over every NAL unit, within the maximum of its profile and level and within the `MaxIntervalFrames` limits of the Basic Video Profile, both for the link rate of its port and for a stream at 720p or smaller at up to 30 frames per second | M | §1.2 |
| EV-30 | As a listener, decodes every stream of a profile and level that its H.264 control lists and of every lower level of that profile, and presents each picture at its presentation time | M | §1.2 |
| EV-31 | Has an H.264 CONTROL of type `0x8C1F6436C1000004` for its H.264 stream, whose options are the profiles and levels it sends or decodes, and whose current value on a listener is the option with the greatest numeric value | M | §5 |
| EV-37 | As a talker, sends no B pictures | R | §1.2 |
| EV-38 | As a talker, reserves no more `MaxIntervalFrames` than its highest bit rate needs | R | §1.2 |
