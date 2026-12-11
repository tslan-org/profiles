# Basic Audio Profile

This tsLAN profile specifies the basic requirements for audio streaming compatibility.

Talkers and listeners of this profile shall also meet the AVB Core Profile, which specifies how they synchronize, reserve bandwidth and connect their streams.

Version: 1.1-draft

---

## 1. Stream Format

Talkers and listeners shall use the following format:

| Parameter | Value |
|-----------|-------|
| Format | AAF (AVTP Audio Format) |
| Bit depth | 24-bit samples packed in 32-bit integers |
| Sample rate | 48 kHz |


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

## 4. Conformance

| ID | Requirement | Reference |
|----|-------------|-----------|
| | **Talker and listener** | |
| BA-01 | Uses AAF with 24-bit samples packed in 32-bit integers, at 48 kHz | §1 |
| BA-02 | Supports SR Class B, with one frame every 250 µs that carries 12 samples per channel | §2 |
| BA-03 | Supports SR Class A, with one frame every 125 µs that carries 6 samples per channel, if it can handle 8000 frames per second on each of its streams | §2 |
| BA-04 | Supports the 2-channel stream and the 8-channel stream in each SR class it supports, however many channels it has | §3 |
| BA-05 | If it supports a larger stream size, supports every smaller stream size of the table | §3 |
| BA-06 | Keeps each frame of a stream within one Ethernet frame, with an AVTPDU of at most 1500 octets | §3 |
| BA-07 | Assigns channels from the lowest channel number up, and leaves unused channels empty | §3 |
| BA-08 | As a talker, does not send a Class B stream at Class A's frame rate, two 6-sample frames every 250 µs (recommended) | §2 |
