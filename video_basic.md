# Basic Video Profile

This tsLAN profile specifies the basic requirements for video streaming compatibility: video without content protection, up to 1080p at 30 frames per second.

Version: 1.0-draft

---

## Stream Formats

Every talker and listener must support MJPEG, so any talker and any listener share at least one format. H.264 is optional: talkers should offer it in addition to MJPEG, and listeners may accept it.

| Format | Talkers | Listeners |
|--------|---------|-----------|
| MJPEG | Must offer | Must accept |
| H.264 | Should offer | May accept |

In both formats, video is progressive, at up to 30 frames per second, without content protection.

MJPEG is the easier format for a listener to decode, while H.264 needs a fraction of MJPEG's bandwidth, so a talker that offers both lets each listener choose (informative).

### MJPEG

| Parameter | Value |
|-----------|-------|
| Format | CVF (Compressed Video Format, IEEE 1722-2016 Clause 8), `format_subtype` MJPEG |
| Payload | JPEG as carried by RFC 2435: baseline sequential DCT with the standard Huffman tables |
| Sampling | Type 0 (4:2:2) or type 1 (4:2:0), RFC 2435 §4.1 |

A talker may send either type, and listeners must accept both. Types 64 and 65, which are types 0 and 1 with restart markers, are optional: a talker sends them only to a listener that lists them among its stream formats.

Talkers include the quantization tables in the first AVTPDU of every frame, with a Q value from 128 to 255 and a non-zero Length (RFC 2435 §3.1.8 and §4.2), so that a listener can decode the first complete frame it receives. Listeners must also accept a Q value from 1 to 99, for which RFC 2435 §4.2 specifies how to compute the tables.

Samples are full-range YCbCr as defined by JFIF (ITU-T T.871), which is what JPEG encoders and decoders assume unless told otherwise.

Each JPEG frame is decoded independently, so a lost AVTPDU affects only its own frame, not the frames that follow (informative).

### H.264

| Parameter | Value |
|-----------|-------|
| Format | CVF, `format_subtype` H264 (IEEE 1722-2016 §8.5) |
| Payload | H.264 as carried by RFC 6184, in non-interleaved mode (see Sending a Stream) |
| Profile | Constrained Baseline (ITU-T H.264 §A.2.1.1) |
| Level | 4.0 or lower: 1080p at 30 frames per second requires 4.0, and 720p requires only 3.1 |
| Sampling | 4:2:0, 8 bits per sample |

A listener that accepts H.264 must decode every H.264 stream this profile allows: Constrained Baseline up to level 4.0, at either picture size. The H.264 stream format does not identify the profile, level or picture size (see Discovery), so a listener cannot advertise support for only some of these streams.

Any H.264 decoder for the Baseline, Main or High profile can decode Constrained Baseline. Constrained Baseline has no B pictures, so pictures arrive in display order (informative).

A talker sends its sequence and picture parameter sets in the stream before every IDR picture, and sends an IDR picture at least once a second, so a listener that joins a stream or loses part of it resumes decoding within a second. IEEE 1722.1-2021 provides no way for a listener to request an IDR picture (informative).

A talker either sends BT.709 limited-range colour, the usual choice for HD, or describes its colour in the stream's VUI (ITU-T H.264 Annex E). Where the stream includes such a description, the listener follows it.

In H.264, a lost AVTPDU can corrupt every picture up to the next IDR picture, whereas in MJPEG it affects only one frame (informative).

---

## Picture Sizes

Video is sent in the following picture sizes, with square pixels:

| Picture size | Width × height | RFC 2435 width, height (8-pixel units) |
|--------------|----------------|----------------------------------------|
| 720p | 1280 × 720 | 160, 90 |
| 1080p | 1920 × 1080 | 240, 135 |

**MJPEG.** Every talker and listener must support 720p, so any talker and any listener share at least one picture size. A talker that offers 1080p must also offer 720p, and a listener that accepts 1080p must also accept 720p. Other sizes are optional.

**H.264.** A talker sends 720p or 1080p, and a listener that accepts H.264 must decode both. As H.264 encoders usually do, a talker codes a 1080p picture as 1920 × 1088 and crops it to 1080 lines in the sequence parameter set.

A listener handles each frame at the picture size it was sent in, and scales it to its display as it sees fit.

---

## SR Class

Talkers and listeners must support SR Class B. SR Class A is optional.

A talker spreads each frame over as much as one frame period (see Sending a Stream), far longer than Class A's 2 ms latency, so Class A offers video little benefit (informative).

---

## Sending a Stream

Each AVTPDU is at most 1500 octets (IEEE 1722-2016 §4.4.4.10) and carries data from only one video frame.

**MJPEG.** A talker fragments each JPEG frame in order, as RFC 2435 specifies (IEEE 1722-2016 §8.4.4). It sets the M bit in the frame's last AVTPDU (§8.4.2.3), and sets `tv` and the presentation time in that AVTPDU only (§8.4.2.2).

**H.264.** A talker packetizes each access unit, which is one video frame, in the non-interleaved mode of RFC 6184 (its §6.3), using single NAL unit packets, STAP-A and FU-A, in decoding order. Listeners must accept all three packet types. Talkers do not use STAP-B, MTAP or FU-B, the packet types of the interleaved mode, even though IEEE 1722-2016 §8.5.4 allows them. A talker sets the M bit in the access unit's last AVTPDU (§8.5.2.4). It sets `tv` and the presentation time in each AVTPDU that ends a NAL unit (§8.5.2.2), with the same presentation time for every NAL unit of the access unit. It sets `ptv` and `h264_timestamp`, RFC 6184's 90 kHz timestamp, in every AVTPDU (§8.5.2.3 and §8.5.3.1).

**Reservation.** A video stream reserves at most one AVTPDU of up to 1500 octets per Class B interval, that is, a `MaxIntervalFrames` of 1 and a `MaxFrameSize` of at most 1500, about 49 Mb/s on the wire. A talker may reserve less, and should do so at 720p. Listeners must accept any stream within this reservation.

**Pacing.** A talker sends no more AVTPDUs in each Class B interval than its reservation allows, so it spreads each video frame across the frame period rather than sending it in a burst (IEEE 1722-2016 §8.1). It limits each frame to the data its reservation can carry in one frame period, reducing picture quality where necessary. At 30 frames per second and the largest reservation, the limit is about 195,000 octets of video data per frame. In H.264 the limit also applies to IDR pictures, which are the largest.

**Presentation time.** A talker sets each frame's presentation time to the time the complete frame is available from its encoder (§8.2.1.1), plus one frame period to send it, plus the stream's maximum transit time, which by default is 50 ms for Class B (IEEE 1722-2016 Table 3). A listener presents each frame at its presentation time, so it does not need to know the frame rate. A listener drops any frame that arrives incomplete.

Streams may use 75% of a 100 Mb/s link, and a 1080p MJPEG stream at the largest reservation takes about two-thirds of that share. This leaves room for audio but not for a second such video stream. An H.264 stream's reservation is set by its largest picture, usually an IDR picture, and is often far smaller (informative).

---

## Discovery

A talker lists each format it offers among the formats of its STREAM_OUTPUT descriptor, and a listener lists each format it accepts among the formats of its STREAM_INPUT descriptor, using the stream formats of IEEE 1722-2016 Annex I.2.5.

The MJPEG stream format (Annex I.2.5.2) encodes the RFC 2435 type, and the width and height in RFC 2435's 8-pixel units. A listener therefore lists both types at each picture size it accepts.

The H.264 stream format (Annex I.2.5.3) identifies only the format itself, with no profile, level or picture size. A talker that lists it sends only streams this profile allows, and a listener that lists it must decode all of them, taking the picture size from the sequence parameter set.

Neither stream format includes the frame rate. A talker reports its frame rate as the current sampling rate of its VIDEO_CLUSTER descriptor (IEEE 1722.1-2021 §7.2.17), and its content protection as NONE (Table 7-131).

Audio that accompanies a video stream is carried in separate streams under the Basic Audio Profile. A talker derives the presentation times of both from the same capture instant, so listeners that share a time base keep them in sync (informative).

---

## Beyond This Profile (informative)

The Extended Video Profile is expected to add:

- **More of H.264:** the Main and High profiles and levels above 4.0, with a way to advertise them, since the IEEE 1722-2016 H.264 stream format has no fields for them, and a way for a listener to request an IDR picture.
- **H.265 and AV1**, which the 2025 revision of IEEE 1722 was chartered to add.
- **Raw video** in RVF (IEEE 1722-2016 Clause 12) on gigabit links, where 720p at 30 frames per second fits but 1080p does not, defining the component order and sample packing that Clause 12 leaves open.
- **60 frames per second**, and interlaced video for sources that need it.
