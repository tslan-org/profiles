# Extended Audio Profile

This tsLAN profile specifies the extended requirements for audio streaming compatibility. All requirements of the Basic Audio Profile apply, with the following additions.

Version: 1.0-draft

---

## 1. Stream Format

Talkers and listeners shall also support the following formats:

| Parameter | Value |
|-----------|-------|
| Format | AAF (AVTP Audio Format) |
| Bit depth | 24-bit samples packed in 32-bit integers, and 32-bit samples, as in the Basic Audio Profile |
| Sample rate | 96 kHz and 192 kHz |

---

## 2. SR Class

Talkers and listeners shall support both SR Class A and SR Class B at every sample rate. The Basic Audio Profile's exemption from Class A, for devices that cannot handle 8000 frames per second, does not apply.

Each class sends one frame per class interval, so a frame holds more samples at higher sample rates:

| SR class | Samples per frame at 48 kHz | at 96 kHz | at 192 kHz |
|----------|-----------------------------|-----------|------------|
| A | 6 | 12 | 24 |
| B | 12 | 24 | 48 |

As in the Basic Audio Profile, a stream size is required in an SR class only if its frames fit in one Ethernet frame. Talkers and listeners shall therefore support, at each sample rate and in each SR class, the 2-channel stream, and the 8-channel stream where its frames fit. The largest stream size in each class is:

| Sample rate | Class A | Class B |
|-------------|---------|---------|
| 48 kHz | 32 channels | 16 channels |
| 96 kHz | 16 channels | 8 channels |
| 192 kHz | 8 channels | 2 channels |

---

## 3. Conformance

In the Status column, M is mandatory, R is recommended and O is optional.

| ID | Requirement | Status | Reference |
|----|-------------|--------|-----------|
| | **Talker and listener** | | |
| EA-01 | Meets every requirement of the Basic Audio Profile, apart from its exemption from SR Class A | M | §2 |
| EA-02 | Supports AAF at 96 kHz and at 192 kHz, with 24-bit samples packed in 32-bit integers and with 32-bit samples | M | §1 |
| EA-03 | Supports both SR Class A and SR Class B at every sample rate, with the samples per frame of the table | M | §2 |
| EA-04 | Supports, at each sample rate and in each SR class, the 2-channel stream, and the 8-channel stream where its frames fit in one Ethernet frame | M | §2 |
