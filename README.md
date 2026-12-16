# tsLAN Profiles

tsLAN profiles are short specifications that close the gaps between the IEEE standards for time-sensitive networking and devices that work together. Each profile covers one subject and states its conformance requirements.

A profile's requirements are a minimum. A requirement to support one format, size or rate does not exclude another: anything a profile does not require is optional and allowed, unless the profile states that a device shall not do it.

All profiles are drafts. The version of each is given at the top of its file.

## Network

| Profile | Version | Subject |
|---------|---------|---------|
| [AVB Core](avb_core.md) | 0.9-draft | The smallest set of clarifications to gPTP and stream reservation that devices need in order to synchronize, reserve and connect reliably, in any domain |
| [AVB Lite](avb_lite.md) | 1.0-draft | A working, if degraded, path for AVB endpoints over Ethernet switches that are not AVB bridges |
| [AVB Wireless](avb_wireless.md) | 1.1-draft | AVB and AVB Lite streams across one IEEE 802.11 hop |

The other profiles build on AVB Core, and require their devices to meet it.

## Audio

| Profile | Version | Subject |
|---------|---------|---------|
| [Basic Audio](audio_basic.md) | 1.1-draft | Basic requirements for audio streams |
| [Extended Audio](audio_extended.md) | 1.1-draft | Further audio formats, in addition to Basic Audio |

## Video

| Profile | Version | Subject |
|---------|---------|---------|
| [Basic Video](video_basic.md) | 1.1-draft | Raw video, MJPEG and H.264, with picture sizes that follow the link rate |
| [Extended Video](video_extended.md) | 0.9-draft | Larger pictures up to 4320p at 120 Hz, 4:4:4, 10-bit and HDR raw video, in addition to Basic Video, with JPEG XS and the Main and High profiles of H.264 optional |

## Voice and Calling

| Profile | Version | Subject |
|---------|---------|---------|
| [Voice Assistant](voice_assistant.md) | 1.0-draft | Audio endpoints that hold spoken conversations with a voice assistant on the network |
| [AV Calling](av_calling.md) | 1.0-draft | Calls between two computers on the same network, with sound and pictures or with sound alone |

## Robotics

| Profile | Version | Subject |
|---------|---------|---------|
| [Robotics](robotics.md) | 1.0-draft | On-body robotics networks: synchronized actuation, perception, and coexistence with AVB media |
| [Robotics TSCF Streams](robotics_tscf.md) | 1.0-draft | AVB stream types for sensor data and actuator control |

## Requirement IDs

Each conformance requirement has an ID made of its profile's prefix and a number, such as `CORE-04`. Test tools and reports cite requirements by these IDs.

| Prefix | Profile |
|--------|---------|
| `CORE` | AVB Core |
| `LITE` | AVB Lite |
| `WL` | AVB Wireless |
| `BA` | Basic Audio |
| `EA` | Extended Audio |
| `BV` | Basic Video |
| `EV` | Extended Video |
| `VA` | Voice Assistant |
| `CALL` | AV Calling |
| `ROBO` | Robotics |
| `TSCF` | Robotics TSCF Streams |

An ID stays with its requirement in later versions of the profile, and is never given to another requirement, even after its own is removed. A new requirement takes the next number not yet used.

Each requirement also has a status:

| Status | Meaning |
|--------|---------|
| M | Mandatory. A device that the requirement applies to meets it |
| R | Recommended. A device should meet it, and conforms without it |
| O | Optional. A device may meet it |

A requirement applies to the devices named by the heading above it in the table, and by any condition in its own text, such as "As a talker" or "If it supports Class A".

`scripts/check_requirement_ids.py` checks that every requirement has an ID and a status, and that no ID or prefix is used twice. It runs on every push.

## License

MIT, see [LICENSE](LICENSE).
