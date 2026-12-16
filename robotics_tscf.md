# Robotics TSCF Streams Profile

This tsLAN profile defines AVB stream types for sensor data and actuator control. These streams are carried as IEEE 1722 TSCF streams, reserved in the same way as audio and video streams, and described and connected through IEEE 1722.1.

Version: 1.0-draft

---

## 1. Scope

Robots, machines and vehicles stream measurements to controllers, and setpoints to actuators, at rates from a few hertz to a few kilohertz. IEEE 1722 can already carry such data in its control formats, and IEEE 1722.1 can describe and connect the streams, but neither standard specifies which messages to use, what the values mean, or how to reserve bandwidth for the streams. This profile specifies all three, so that a sensor and a controller from different makers can be connected as easily as a microphone and an amplifier.

This profile specifies:

- **Stream types:** sensor, setpoint and control streams, all TSCF (§2).
- **Value formats:** standard layouts for common measurements, in SI units (§3).
- **Timing:** what the stream and message timestamps mean (§4).
- **SR classes:** one additional SR class, Class C, for control loops, and the use of Classes A and B for other streams and as a fallback (§5).
- **Packing:** how many values and messages go in one frame (§6).
- **Discovery and connection:** how IEEE 1722.1 describes each stream's contents (§7).

Control laws, functional safety, and media-like sensors such as cameras and microphones are out of scope.

### 1.1 Roles

- **Sensor talker:** an ATDECC entity that samples one or more sensors and sends sensor streams.
- **Actuator listener:** an ATDECC entity that receives setpoint or control streams and applies them.
- **Motion controller:** an ATDECC entity that receives sensor streams and sends setpoint or control streams. This profile calls it a motion controller to distinguish it from an ATDECC controller.
- **ATDECC controller:** the ATDECC role that enumerates entities and connects their streams.
- **Bridge:** an AV bridge that forwards and shapes the streams and, if it is able to, supports Class C (§5).

### 1.2 Relation to Other Profiles

- **AVB Core Profile:** every sensor talker, actuator listener, motion controller and bridge shall meet the AVB Core Profile. This profile adds Class C and its reservation (§5).
- **Basic Audio Profile:** a sensor channel sampled faster than 4 kHz, such as a contact microphone or a tactile vibration pickup, is treated as audio for transport purposes and is carried as an AAF stream under the Basic Audio Profile (informative).
- **Basic Video Profile:** sensors that produce images, such as cameras and optical tactile sensors, use the Basic Video Profile.
- **Robotics Profile:** the Robotics Profile's joint command and joint state arrays are control streams of this profile (§2.3), with `gpc_msg_id` `8C:1F:64:36:C0:08` as their cluster format. The data from its IMUs, force/torque sensors and tactile maps can be carried as sensor streams of this profile. Its safety heartbeat and safety state machine remain defined in the Robotics Profile, and the Working Clock that it uses is defined in the AVB Core Profile (§2.4).
- **Classes A and B:** Entities that use only Classes A and B need no changes: they ignore this profile's streams and SR class. However, Class C is queued above Classes A and B, so on a port that carries both Class C and Class A or B streams, Class C traffic adds to the latency of Classes A and B. This profile's §5.1 limits that traffic and requires a network that carries Class A streams to check that Class A stays within its 2 ms latency bound.

### 1.3 Draft Notes (informative)

The following points remain open in this draft:

- Compact integer value formats, intended for low-bandwidth links, may follow in a later revision.
- Setpoint semantics for drives (modes, enabling, faults) are left to profiles such as the Robotics Profile. Alignment with the IEC 61800-7 drive profiles is a candidate for a later revision.
- SR classes beyond Class C, such as Classes D and E at priorities 5 and 4 for event and sensor streams, are deferred. They may follow if bench measurements show that Classes A, B and C are not sufficient (§5.1).

---

## 2. Stream Types

### 2.1 Common Rules

Every stream of this profile:

- shall be a TSCF stream as defined in IEEE 1722-2016 §9.3 (`subtype` `0x05`), with `sv = 1`;
- shall carry one or more ACF messages (IEEE 1722-2016 §9.4.1) in each AVTPDU, all of the one message type that its stream format lists;
- shall be reserved in an SR class (§5) and connected with ACMP like any other stream.

NTSCF is not used. NTSCF has no presentation time, and IEEE 1722-2016 Annex I defines no stream format for it, so IEEE 1722.1 cannot describe an NTSCF stream (informative).

A TSCF stream may list up to four message types (IEEE 1722-2016 Annex I.2.7), but this profile's clusters and mapping (§7) describe only streams of a single message type. A stream that mixes message types in one AVTPDU is defined by the profile that uses it (informative).

| Stream type | Direction | ACF message | SR class (§5) |
|-------------|-----------|-------------|---------------|
| Sensor | Sensor talker to motion controller | `ACF_SENSOR` (`0x08`) | C or A if the stream feeds a control loop; otherwise B or A |
| Event | Sensor talker to motion controller | `ACF_SENSOR` (`0x08`) | C or A |
| Setpoint | Motion controller to actuator listener | `ACF_SENSOR` (`0x08`) | C or A |
| Control | Motion controller to actuator listener, or the reverse | `ACF_GPC` (`0x05`) | C or A |

### 2.2 Sensor, Event and Setpoint Streams

Sensor, event and setpoint streams shall carry values in `ACF_SENSOR` messages (IEEE 1722-2016 §9.4.10). Each message shall carry the values of one SENSOR_CLUSTER (this profile's §7.2), with its fields set as follows:

| Field | Value |
|-------|-------|
| `mtv` | 1 in sensor and event streams; 0 in setpoint streams unless their value format specifies otherwise |
| `num_sensors` | The number of values, as specified by the value format (§3); 0 means 128 |
| `sz` | 0: 4-octet values |
| `sensor_group` | The cluster's signal number within the stream, 0 to 63 (this profile's §7.3) |
| `message_timestamp` | The acquisition time (§4.2) |
| `sensor_msg_payload` | The values, in the order of the value format |

- **Sensor stream:** shall be sent every sample period, whether or not the values have changed.
- **Event stream:** shall be sent only when the sensor talker detects an event, such as a contact, a slip or a threshold crossing. Each message shall carry the values that triggered it, and its `message_timestamp` gives the time at which the event happened. What counts as an event is set by the sensor talker's maker or through the sensor talker's CONTROL descriptors.
- **Setpoint stream:** shall be sent every control cycle. An actuator listener shall apply the values at the stream's presentation time (§4.1).

  Setpoint streams are suited to actuators that are driven by plain values, such as a joint position or a valve opening (informative).

Setpoint streams use `ACF_SENSOR` rather than `ACF_SENSOR_BRIEF` so that sensor, event and setpoint streams share one message type and one stream format (§7.1). As a result, setpoint streams carry 8 unused timestamp octets per message (informative).

### 2.3 Control Streams

Control streams shall carry `ACF_GPC` messages (IEEE 1722-2016 §9.4.7). They are used for setpoints and replies that need more than plain values, such as gains, modes, flags and end-to-end protection.

- The `gpc_msg_id` identifies the payload layout. It is an EUI-48 that the profile or maker defining the layout assigns from its own MA-L, MA-M or MA-S (IEEE 1722-2016 §9.4.7.2).
- The defining profile or maker specifies the layout, its timing and any integrity checks. The Robotics Profile's joint arrays are one such layout.
- The cluster format (this profile's §7.2) of a control stream is its `gpc_msg_id`, so that an ATDECC controller can tell control streams apart.

---

## 3. Value Formats

### 3.1 Encoding

The value formats of this profile shall carry each value as an IEEE 754 binary32 value in big-endian byte order, in the SI unit that the format specifies.

- **Sensor and event streams:** a value that a sensor cannot provide for a sample, such as the value of an axis that is out of range, shall be sent as a quiet NaN, and a listener shall treat it as missing.
- **Setpoint streams:** a motion controller shall not send NaN. An actuator listener shall treat a NaN setpoint as invalid, and shall handle it in the same way as a setpoint lost with its frame.
- **Control streams:** NaN handling is specified by the defining profile; the Robotics Profile rejects a joint command that contains a NaN.
- Vectors are expressed in the sensor's own right-handed coordinate frame, as documented by its maker (informative).

### 3.2 Identification

A value format is identified by an EUI-48, which is carried as the cluster format (this profile's §7.2). A format is either one defined by this profile (§3.3) or a maker's own format. A maker's own format is identified by an EUI-48 from the maker's MA-L, MA-M or MA-S, and its layout is documented by the maker. A listener accepts a cluster only if it knows the cluster's format.

### 3.3 tsLAN Value Formats

| Format ID | Name | Values (`num_sensors`) | Order and unit |
|-----------|------|------------------------|----------------|
| `8C:1F:64:36:C0:10` | Linear acceleration | 3 | x, y, z, in m/s² |
| `8C:1F:64:36:C0:11` | Angular velocity | 3 | x, y, z, in rad/s |
| `8C:1F:64:36:C0:12` | Orientation | 4 | Unit quaternion w, x, y, z |
| `8C:1F:64:36:C0:13` | Magnetic field | 3 | x, y, z, in T |
| `8C:1F:64:36:C0:14` | Force and torque | 6 | Fx, Fy, Fz in N, then Tx, Ty, Tz in N·m |
| `8C:1F:64:36:C0:15` | Joint position | 1 to 128 | One per joint, in rad (revolute) or m (prismatic) |
| `8C:1F:64:36:C0:16` | Joint velocity | 1 to 128 | One per joint, in rad/s or m/s |
| `8C:1F:64:36:C0:17` | Joint torque or force | 1 to 128 | One per joint, in N·m or N |
| `8C:1F:64:36:C0:18` | Pressure | 1 to 128 | One per taxel or port, in Pa |
| `8C:1F:64:36:C0:19` | Temperature | 1 to 128 | One per point, in °C |
| `8C:1F:64:36:C0:1A` to `8C:1F:64:36:C0:1F` | Reserved | | For later formats |

The same formats are used in sensor, event and setpoint streams: for example, a joint position cluster in a setpoint stream carries target positions (informative).

**Value counts.** For a format of 1 to 128 values, a talker shall keep a cluster's `num_sensors` fixed while the stream is running. Value *i* belongs to the cluster's *i*th joint, taxel or point, in the order documented by the talker's maker. A listener shall use the values at the indices it is configured to use, shall treat an index at or beyond `num_sensors` as missing, and shall ignore all other values.

The IEEE 1722.1-2021 SENSOR_CLUSTER descriptor has no field for a value count, so motion controllers and actuator listeners learn the count from configuration or from the first message they receive (informative).

---

## 4. Timing

### 4.1 Presentation Time

The `avtp_timestamp` of each AVTPDU shall be its presentation time (IEEE 1722-2016 §4.3.2), with `tv = 1`:

- **Sensor and event streams:** the acquisition time of the AVTPDU's values plus the stream's maximum transit time.
- **Setpoint and control streams:** the time at which the actuator listener applies the values. The motion controller shall choose this time, no earlier than the time at which it transmits the AVTPDU plus the maximum transit time.

### 4.2 Acquisition Time

In sensor and event streams, the `message_timestamp` of each `ACF_SENSOR` message shall be the time at which the values were sampled, or at which the event happened, in nanoseconds of gPTP time, as given by IEEE 1722-2016 Equation (10). All the messages in one AVTPDU of a sensor stream shall have the same acquisition time (this profile's §6).

### 4.3 Time Base

Timestamps are expressed in the time of the gPTP domain that the entity's clock domain follows, which is domain 0 unless a profile specifies otherwise. The Robotics Profile uses the Working Clock domain of the AVB Core Profile, §2.4 (informative).

### 4.4 Rates

Sensor streams shall run at 1 Hz to 4 kHz, and setpoint and control streams at 10 Hz to 4 kHz. The highest event rate of an event stream shall be at most 4 kHz. A cluster's rate is the `current_sampling_rate` of its SENSOR_CLUSTER (this profile's §7.2).

---

## 5. SR Classes and Reservation

### 5.1 Class C

In addition to Classes A and B, IEEE 802.1Q-2022 defines SR classes C to G, which are enabled through management (§35.2.2.9.2, Table 35-6). This profile uses one of them:

| SR class | SRclassID | Priority (default) | classMeasurementInterval (default) | Streams |
|----------|-----------|--------------------|------------------------------------|---------|
| C | 4 | 6 | 500 µs | Setpoint, control and event streams, and sensor streams that feed a control loop |

- **Priority.** IEEE 802.1Q-2022 assigns default priorities only to Classes A and B, and leaves the priorities of the other SR classes to management (§35.2.2.9.2, §12.20.4). This profile's default priority for Class C is 6. A network may map Class C to another priority, provided that every station in the SRP domain uses the same priority (IEEE 802.1Q-2022 §35.1.4); such a network adjusts the queue mapping below to match. A talker shall take the Class C priority from the Domain declaration it receives (IEEE 802.1Q-2022 §35.2.2.9.3), and shall use priority 6 until it receives one.
- **VLAN.** The SRclassVID of Class C is the SR VLAN, VID 2 by default. A talker shall likewise take it from the Domain declaration (IEEE 802.1Q-2022 §35.2.2.9.4).
- **Interval.** The Class C classMeasurementInterval of 500 µs is this profile's default. It is configured through IEEE 802.1Q-2022 §12.20.1, which defines default intervals only for Classes A (125 µs) and B (250 µs). The Domain declaration does not carry the interval, so a network that changes it sets the same value on every bridge and talker in the SRP domain. For example, a network can set the interval to its control cycle, so that a stream that sends one frame per cycle reserves exactly one frame per cycle. A talker shall count its `MaxIntervalFrames` (this profile's §5.3) against that interval.
- **Boundary ports.** A bridge port that is an SRP domain boundary port for Class C shall regenerate the Class C priority in received frames to priority 0, using its Priority Regeneration Override Table (IEEE 802.1Q-2022 §6.9.4, §12.20.3). IEEE 802.1Q-2022 Table 6-5 does the same by default for Classes A and B. As a result, frames from outside the SRP domain cannot use the Class C reservation.
- **PICS.** A bridge or end station that supports Class C shall state this in its PICS, as IEEE 802.1Q-2022 requires for SR classes beyond Class B.

If devices use different Class C intervals, only Class C streams are harmed, because the Class C shaper still bounds Class C traffic. If a bridge's interval is longer than a talker's, the bridge reserves too little bandwidth and delays the stream; if it is shorter, the bridge reserves more bandwidth than the stream uses (informative).

Class C keeps control traffic with deadlines of 500 µs or less separate from the traffic of Classes A and B, whose latency bounds are 2 ms and 50 ms. Further SR classes, such as Classes D and E at priorities 5 and 4, are deferred until bench measurements show that they are needed. Until then, streams that do not need Class C use Class B or Class A (informative).

**Queues.** Each port transmits from a set of queues, one per traffic class, and serves a higher queue before a lower one. In the default mapping for Classes A and B (IEEE 802.1Q-2022 Table 34-1), Classes A and B have the two highest queues, and priorities 7 and 6 are in unshaped queues below them. A bridge that supports Class C shall therefore also configure:

- its Traffic Class Table (IEEE 802.1Q-2022 §12.6.3), so that priorities 7 and 6 are mapped to queues above those of Classes A and B, with a separate queue for each if the port has more than four queues; and
- its Transmission Selection Algorithm Table (IEEE 802.1Q-2022 §12.20.2), so that the Class C queue uses the credit-based shaper, as every SR class does (IEEE 802.1Q-2022 §34.5).

From the highest queue down, the queues are:

| Queue | Port with eight queues | Port with four queues |
|-------|------------------------|-----------------------|
| Highest | Priority 7 | Priority 7 and Class C (priority 6) |
| Second | Class C (priority 6) | Class A (priority 3) |
| Third | Class A (priority 3) | Class B (priority 2) |
| Fourth | Class B (priority 2) | Priorities 0, 1, 4 and 5 |
| Fifth | Priority 5 | |
| Sixth | Priority 4 | |
| Seventh | Priority 0 | |
| Lowest | Priority 1 | |

On a port with eight queues, priorities 0, 1, 4 and 5 keep the queues that IEEE 802.1Q-2022 Table 34-1 assigns them, below the queues of Classes A and B. A profile that shapes or polices priorities 4 and 5 may place them above Classes A and B instead (informative).

**Four queues.** A port with four queues, such as a port on a network controller with four transmit queues, has one queue each for Classes C, A and B, and one more queue. On such a port, priority 7 shares the highest queue with Class C, much as IEEE 802.1Q-2022 Table 34-1 groups priorities together when a port has few queues. Class A has the next queue, then Class B, and priorities 0, 1, 4 and 5 share the lowest queue. The following rules apply to this arrangement:

- the bridge shall police priority 7 traffic on ingress to the rate and burst set by the profile that uses priority 7, and shall add that rate to the Class C idle slope, so that Class C keeps its reservation and Classes A and B keep their latency bounds; and
- a port with more than four queues shall keep priorities 7 and 6 in separate queues.

This arrangement delays priority 7 frames. Instead of being sent ahead of Class C frames, priority 7 frames wait behind any Class C frames already queued, and they also wait for the shaper's credit. Each 676-octet AVTPDU (this profile's §6) queued ahead of a priority 7 frame adds about 57 µs at 100 Mb/s and 6 µs at 1 Gb/s, and each full-size frame adds about 123 µs at 100 Mb/s. A safety profile that needs a tighter bound for priority 7 uses ports with more than four queues (informative).

IEEE 802.1Q-2022 numbers traffic classes upward, starting from the lowest queue (§8.6.6, Tables 8-5 and 34-1). In those terms, priorities 0 to 7 map to traffic classes 1, 0, 4, 5, 2, 3, 6 and 7 on a port with eight queues, and to 0, 0, 1, 2, 0, 0, 3 and 3 on a port with four queues. Hardware may number its queues in the opposite order: for example, the Intel I226 numbers its highest queue 0 (informative).

This profile leaves priority 7 for safety profiles to use, for example for the Robotics Profile's safety heartbeat. Traffic at priority 7 is shaped or policed so that the shaped classes below it keep their reservations, as IEEE 802.1Q-2022 §34.5 b) and Annex L.1 require.

**Sharing a port with Classes A and B.** Class C is queued above Classes A and B, so Class C traffic adds to the interference that Class A and Class B frames experience at each hop (IEEE 802.1Q-2022 Annex L.3). On a port that carries Class A or Class B streams:

- the bridge shall keep the total bandwidth reserved for Classes A, B and C within 75% of the port's transmit rate, through the deltaBandwidth of each class (IEEE 802.1Q-2022 §34.3); and
- a network that carries Class A streams checks that Class A stays within its 2 ms latency bound over the most hops that a Class A stream crosses, taking into account the largest bursts that Class C and priority 7 can send. The Robotics Profile's §3.2 calculates one such case and obtains about 48 µs per hop on a 1 Gb/s trunk (informative).

### 5.2 Choosing a Class

A talker learns which SR classes are available on its port from the MSRP Domain declarations it receives (IEEE 802.1Q-2022 §35.2.2.9).

- **Setpoint, control and event streams, and sensor streams that feed a control loop:** shall use Class C if the talker's port declares Class C, and Class A if it does not.
- **Other sensor streams:** shall use Class B, or Class A if they need its lower latency.

For Class B, a talker sets the CLASS_B flag in its STREAM_INFO as usual.

**Failure along the path.** A Class C reservation requires every bridge between the talker and the listener to support Class C. If a bridge does not, as at an SRP domain boundary for Class C, MSRP turns the Talker Advertise into a Talker Failed (IEEE 802.1Q-2022 §35.2.2.8.7, with failure codes in Table 46-15), listeners declare Listener Asking Failed (IEEE 802.1Q-2022 §35.1.2.2), and the stream is not forwarded. A talker that receives only Listener Asking Failed declarations for a Class C stream shall withdraw the stream and declare it again in Class A.

IEEE 1722.1-2021 STREAM_INFO can signal only Classes A and B, and a CLASS_B flag of 0 means Class A, so an ATDECC controller shows a Class C stream as a Class A stream. On the wire, the stream still uses the Class C priority, taken from the Domain declaration (informative).

### 5.3 Reservation

A talker shall declare each stream's TSpec as defined in IEEE 802.1Q-2022 §35.2.2.8.4: `MaxFrameSize` is the size of the stream's largest AVTPDU, and `MaxIntervalFrames` is the largest number of AVTPDUs that the talker sends for the stream in one classMeasurementInterval, with a minimum of 1. A talker shall reserve bandwidth for an event stream's highest event rate.

Because `MaxIntervalFrames` is at least 1, a stream whose frame period is longer than its class's classMeasurementInterval reserves more bandwidth than it uses. The example below is a 1 kHz IMU stream with two clusters, linear acceleration and angular velocity, which has 72-octet AVTPDUs and 114 octets per frame on the wire (informative):

| SR class | Interval | Reserved | Used |
|----------|----------|----------|------|
| C | 500 µs | 1.82 Mb/s | 0.91 Mb/s |
| B | 250 µs | 3.65 Mb/s | 0.91 Mb/s |
| A (fallback) | 125 µs | 7.30 Mb/s | 0.91 Mb/s |

A network whose control cycle is 1 ms can set the Class C interval to match it, and the stream then reserves only the 0.91 Mb/s that it uses (informative).

### 5.4 Fast Start

If streams need to run before MSRP has converged, as at a robot's power-on, bridges may hold static reservations and forwarding entries for them, and talkers send without waiting for listener registrations. The Robotics Profile does this for its core body streams (informative).

---

## 6. Packing

- **One frame per sample instant.** A sensor talker shall put all the clusters that it samples at the same instant and at the same rate into one AVTPDU, with one `ACF_SENSOR` message per cluster. Clusters sampled at different rates go in different streams.
- **Streams per device and rate.** A sensor talker shall send one sensor stream for each sampling rate it uses, not one stream per sensor.
- **Control per actuator group.** A motion controller shall send one setpoint or control stream for each group of actuators that act together, such as a limb, rather than one stream for all actuators. Within the stream, each actuator uses its own clusters or slots.
- **Size.** An AVTPDU should not exceed 676 octets. This limit keeps forwarding time short on 100 Mb/s links. If a profile adds a CRC-32C end-to-end check, the limit also keeps that check at Hamming distance 6 (up to 5,243 data bits); the Robotics Profile adds such a check over its payload and 14 octets of header and implicit identifier.
- **Small frames.** An AVTPDU shorter than 42 octets, such as one carrying a single cluster of one value, is padded to the minimum size of a tagged Ethernet frame in any case, so packing a second small cluster into it adds little to the frame's length on the wire (informative).

Each frame of a sensor stream carries about 66 octets of Ethernet and TSCF overhead, and each `ACF_SENSOR` message adds 12 more octets. Packing several clusters into one frame therefore increases the share of the link's capacity that carries values: values make up about 13% of a frame that carries a single 3-value cluster, and about 30% of a frame that carries four such clusters (informative).

---

## 7. Discovery and Connection

### 7.1 Stream Formats

A STREAM_OUTPUT or STREAM_INPUT of this profile shall list the TSCF stream format defined in IEEE 1722-2016 Annex I.2.7, with `m = 0`, `t0v = 1`, `type_0` set to `ACF_SENSOR` or `ACF_GPC`, and the other types marked as not valid.

### 7.2 Clusters

Each stream's contents shall be described by SENSOR_CLUSTERs (IEEE 1722.1-2021 §7.2.18) of the stream's STREAM_PORT_OUTPUT or STREAM_PORT_INPUT:

- `current_format` shall be a vendor-defined sensor cluster format (IEEE 1722.1-2021 §7.3.12.2, Figure 7-26), with `v = 1`, `type = 0`, the reserved bits set to 0, and `format_eui48` set to the cluster's value format (this profile's §3.2) or, for a control stream, to the stream's `gpc_msg_id` (this profile's §2.3).
- `current_sampling_rate` shall be the cluster's rate (IEEE 1722.1-2021 §7.3.1) or, for an event stream, its highest event rate.
- The `object_name` or `localized_description` states what the cluster measures or drives, such as "left wrist force/torque" (informative).

### 7.3 Mapping

A SENSOR_MAP (IEEE 1722.1-2021 §7.2.21), or GET_SENSOR_MAP for dynamic mappings (IEEE 1722.1-2021 §7.4.50), shall map each cluster to its stream. In each mapping, `mapping_stream_signal` shall be the `sensor_group` of the cluster's `ACF_SENSOR` messages, so it is in the range 0 to 63 even though the field is 16 bits wide; for a control stream, it shall be 0.

### 7.4 Connection

An ATDECC controller connects these streams with ACMP, like any other streams. It shall connect a talker's stream to a listener only if every cluster that the listener maps has the same format as the talker's cluster for the same signal.

---

## 8. Conformance

In the Status column, M is mandatory, R is recommended and O is optional.

| ID | Requirement | Status | Reference |
|----|-------------|--------|-----------|
| | **Sensor talker** | | |
| TSCF-01 | Sends sensor and event streams as TSCF streams of `ACF_SENSOR` messages, with `sz = 0` and one message per cluster | M | §2.1, §2.2 |
| TSCF-02 | Encodes values in a tsLAN value format or in its maker's documented format, as big-endian binary32 values, with NaN for missing values | M | §3 |
| TSCF-03 | Sets `avtp_timestamp` to the presentation time and `message_timestamp` to the acquisition time | M | §4 |
| TSCF-04 | Uses Class C for event streams and for sensor streams that feed a control loop if its port declares Class C, and Class A otherwise or if the Class C reservation fails; uses Class B or A for other sensor streams; declares a TSpec that conforms to §5.3 | M | §5 |
| TSCF-05 | Takes the Class C priority and VID from the Domain declaration, using 6 and 2 until it receives one, and counts frames against the SRP domain's Class C interval | M | §5.1 |
| TSCF-06 | Packs the clusters of one sample instant into one AVTPDU, and sends one stream per rate | M | §6 |
| TSCF-07 | Describes each stream with the TSCF stream format, SENSOR_CLUSTERs and a sensor mapping | M | §7 |
| TSCF-23 | Sends a sensor stream every sample period, whether or not the values have changed, and an event stream only when it detects an event, with the values that triggered it | M | §2.2 |
| TSCF-24 | Keeps a cluster's `num_sensors` fixed while the stream is running | M | §3.3 |
| TSCF-25 | Sends sensor streams at 1 Hz to 4 kHz, and event streams at a highest event rate of at most 4 kHz | M | §4.4 |
| TSCF-26 | Keeps each AVTPDU to 676 octets or less | R | §6 |
| | **Motion controller** | | |
| TSCF-08 | Sends setpoint streams as TSCF streams of `ACF_SENSOR` messages, or control streams as TSCF streams of `ACF_GPC` messages with a registered `gpc_msg_id` | M | §2 |
| TSCF-09 | Sets each AVTPDU's presentation time to the time at which its values apply | M | §4.1 |
| TSCF-10 | Uses SR class C if its port declares Class C, and Class A otherwise or if the Class C reservation fails | M | §5 |
| TSCF-11 | Takes the Class C priority and VID from the Domain declaration, using 6 and 2 until it receives one, and counts frames against the SRP domain's Class C interval | M | §5.1 |
| TSCF-12 | Sends one setpoint or control stream per actuator group | M | §6 |
| TSCF-27 | Sends a setpoint stream every control cycle | M | §2.2 |
| TSCF-28 | Does not send NaN in a setpoint stream | M | §3.1 |
| TSCF-29 | Treats a NaN value in a sensor or event stream as missing | M | §3.1 |
| TSCF-30 | Keeps a cluster's `num_sensors` fixed while the stream is running | M | §3.3 |
| TSCF-31 | Uses the configured indices of a received cluster whose format allows a variable number of values, and treats absent indices as missing | M | §3.3 |
| TSCF-32 | Sends setpoint and control streams at 10 Hz to 4 kHz | M | §4.4 |
| TSCF-33 | Declares a TSpec that conforms to §5.3 | M | §5.3 |
| TSCF-34 | Keeps each AVTPDU to 676 octets or less | R | §6 |
| TSCF-35 | Describes each stream with the TSCF stream format, SENSOR_CLUSTERs and a sensor mapping | M | §7 |
| | **Actuator listener** | | |
| TSCF-13 | Applies setpoint and control values at their presentation time | M | §4.1 |
| TSCF-14 | Treats a NaN setpoint as invalid, in the same way as a lost setpoint, and, for control streams, follows the defining profile | M | §3.1 |
| TSCF-15 | Uses the configured indices of a cluster whose format allows a variable number of values, and treats absent indices as missing | M | §3.3 |
| TSCF-16 | Describes its inputs with SENSOR_CLUSTERs whose formats identify what it accepts | M | §7 |
| | **Bridge** | | |
| TSCF-17 | Supports SR class C, at priority 6 unless configured otherwise, and states this in its PICS; or acts as an SRP domain boundary for Class C | M | §5.1 |
| TSCF-18 | Uses the same Class C priority and interval as the rest of its SRP domain, 6 and 500 µs by default | M | §5.1 |
| TSCF-19 | Regenerates the Class C priority to 0 on ports that are SRP domain boundary ports for Class C | M | §5.1 |
| TSCF-20 | Gives priority 6 a queue that uses the credit-based shaper, and priority 7 a shaped or policed queue, both above the queues of Classes A and B; on a port with four queues, polices priority 7 into the Class C queue and includes its rate in the Class C idle slope | M | §5.1 |
| TSCF-21 | Keeps the bandwidth reserved for Classes A, B and C within 75% of the port's transmit rate if Class A or Class B streams share the port | M | §5.1 |
| | **ATDECC controller** | | |
| TSCF-22 | Connects these streams only between clusters of matching format | M | §7.4 |
