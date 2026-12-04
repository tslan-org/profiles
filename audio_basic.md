# Basic Audio Profile

This tsLAN profile specifies the basic requirements for audio streaming compatibility.

Version: 1.1-draft

---

## Stream Format

Talkers and listeners must use the following format:

| Parameter | Value |
|-----------|-------|
| Format | AAF (AVTP Audio Format) |
| Bit depth | 24-bit samples packed in 32-bit integers |
| Sample rate | 48 kHz |


---

## SR Class

Talkers and listeners must support SR Class B. A device that can handle Class A's frame rate of 8000 frames per second on each of its streams must also support SR Class A.

| SR class | Required | Frames per second | Samples per frame at 48 kHz |
|----------|----------|-------------------|-----------------------------|
| B | Always | 4000 (one every 250 µs) | 12 |
| A | If the device can handle 8000 frames per second | 8000 (one every 125 µs) | 6 |

To support Class B, a talker must be able to send, and a listener to receive, a Class B stream of one frame every 250 µs, carrying 12 samples per channel at 48 kHz. No device is required to handle a Class B stream sent at Class A's frame rate, two 6-sample frames every 250 µs, and talkers should not send one: it takes twice as many frames, and some bridges reserve too little bandwidth for it (AVB Wireless Profile, §4).

Because every device supports Class B, any talker and any listener share at least one SR class.

Class A offers lower latency: IEEE 802.1BA allows a Class A stream 2 ms across seven hops, against 50 ms for Class B. Milan requires Class A but not Class B, so a device that supports only Class B can connect only to those Milan devices that also support Class B (informative).

---

## Channel Layout

Talkers and listeners must carry audio in streams of the following sizes: 2 channels, then 8 channels, doubling up to the largest stream whose frames fit in one Ethernet frame. The number of channels to carry determines the stream size:

| Channels to carry | Stream size to use |
|-------------------|--------------------|
| 1–2 | 2-channel stream |
| 3–8 | 8-channel stream |
| 9–16 | 16-channel stream |
| 17–32 | 32-channel stream (Class A only) |

Each frame of a stream must fit in one Ethernet frame, with an AVTPDU of at most 1500 octets, so a stream size is required in an SR class only if its frames fit. At 48 kHz, a Class B frame holds up to 30 channels and a Class A frame up to 61. The 32-channel stream is therefore Class A only, and no larger stream size fits in either class.

Channels are always assigned from the lowest channel number up. Any unused channels in the stream are left empty.

Every talker and listener must support both the 2-channel and the 8-channel stream in each SR class it supports, however many channels it has, so that a stereo device and an 8-channel device can always connect. A device that supports a larger stream size must also support every smaller size in the table above. Which of its channels a device carries in a smaller stream is up to the implementer.

Support for other channel counts, such as 1, 4 or 6, is optional.
