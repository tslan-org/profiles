# tsLAN Profiles

tsLAN profiles are short specifications that close the gaps between the IEEE standards for time-sensitive networking and devices that work together. Each profile covers one subject and states its conformance requirements.

A profile's requirements are a minimum. A requirement to support one format, size or rate does not exclude another: anything a profile does not require is optional and allowed, unless the profile states that a device shall not do it.

No profile has been ratified yet, so every profile is version 1.0-draft. The version of each is given at the top of its file.

When a profile is ratified, the draft suffix is dropped and that version of the profile is tagged as a release in this repository. The tag is the profile's file name, with hyphens, followed by the version, such as `video-basic-1.0`.

Any change to a profile after a release gives it a new version number:

- The second number goes up when requirements are added or clarified and a device certified to the earlier version still conforms, as from 1.0 to 1.1.
- The first number goes up when a device certified to the earlier version might no longer conform, as from 1.1 to 2.0.

## Network

| Profile | Version | Subject |
|---------|---------|---------|
| [AVB Core](avb_core.md) | 1.0-draft | The smallest set of clarifications to gPTP and stream reservation that devices need in order to synchronize, reserve and connect reliably, in any domain |
| [AVB Lite](avb_lite.md) | 1.0-draft | A working, if degraded, path for AVB endpoints over Ethernet switches that are not AVB bridges |
| [AVB Wireless](avb_wireless.md) | 1.0-draft | AVB and AVB Lite streams across one IEEE 802.11 hop |

The other profiles build on AVB Core, and require their devices to meet it.

## Audio

| Profile | Version | Subject |
|---------|---------|---------|
| [Basic Audio](audio_basic.md) | 1.0-draft | Basic requirements for audio streams |
| [Extended Audio](audio_extended.md) | 1.0-draft | Further audio formats, in addition to Basic Audio |

## Video

| Profile | Version | Subject |
|---------|---------|---------|
| [Basic Video](video_basic.md) | 1.0-draft | Raw video, MJPEG and H.264, with picture sizes that follow the link rate |
| [Extended Video](video_extended.md) | 1.0-draft | Larger pictures up to 4320p at 120 Hz, 4:4:4, 10-bit and HDR raw video, in addition to Basic Video, with JPEG XS and the Main and High profiles of H.264 optional |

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

| Prefix | Profile | Number |
|--------|---------|--------|
| `CORE` | AVB Core | 1 |
| `LITE` | AVB Lite | 2 |
| `WL` | AVB Wireless | 3 |
| `BA` | Basic Audio | 4 |
| `EA` | Extended Audio | 5 |
| `BV` | Basic Video | 6 |
| `EV` | Extended Video | 7 |
| `VA` | Voice Assistant | 8 |
| `CALL` | AV Calling | 9 |
| `ROBO` | Robotics | 10 |
| `TSCF` | Robotics TSCF Streams | 11 |

The Number column gives each profile's number. A device lists the profiles it follows by these numbers in its answer to the profiles query of the AVB Core Profile (its §5.5). A number stays with its profile and is never given to another.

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

Copyright (c) 2026 tsLAN.

The profiles and the other text in this repository are licensed under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/) (CC BY 4.0), see [LICENSE](LICENSE). You may share and adapt them for any purpose, including commercially, if you credit tsLAN, link to the license and say what you changed.

The code in `scripts/` and `.github/` is licensed under the Apache License 2.0, see [scripts/LICENSE](scripts/LICENSE).

Versions published before this change were also offered under the MIT License, and stay available under it.
