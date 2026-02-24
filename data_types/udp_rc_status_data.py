# DATA CODESYS SENDS TO RC
# THIS FILE CONTAINS THE DATA STRUCTURE FOR ALPHA2 1:3 STATUS DATA, SENT FROM THE IPC TO A LISTENING PC
from __future__ import annotations

import struct
from dataclasses import dataclass
from typing import List
import logging

UDP_STATUS_PACKET_SIZE = 1204 #per schema version 4

# Main udpStatusData structure
@dataclass(frozen=True)
class udpStatusData:
    timestamp: int      #ULINT, 8 bytes, Q
    sysTimeUTC_ns: int  #LINT, 8 bytes, q
    rcToCodeSysLatency_ns: int #LINT, 8 bytes, q
    schemaVersion: int  #INT, 2 bytes, h

    workcellSts: 'udpWorkcellSts'
    digitalOutputs: 'udpUnionDigitalOutputs'
    digitalInputs: 'udpUnionDigitalInputs'
    axes: List['udpAxisSts']
    forceSensors: List['udpForceSensorSts']


    @staticmethod
    def get_packet_size() -> int:
        return UDP_STATUS_PACKET_SIZE

    @staticmethod
    def get_format():
        return '=Qqqh'  # ULINT, LINT, LINT, INT

    @staticmethod
    def unpack(data):
        offset = 0

        data_type = udpStatusData
        format = data_type.get_format()
        read_size = struct.calcsize(format)
        unpacked_data = struct.unpack(format, data[offset:offset + read_size])
        offset += read_size
       # print("read_size unpacked_data: " + str(read_size))
        #print("offset: " + str(offset))

        # Unpack workcellSts
        data_type = udpWorkcellSts
        data_format = data_type.get_format()
        read_size = struct.calcsize(data_format)
        #print("read_size udpWorkcellSts: " + str(read_size))
        workcellSts = data_type(*struct.unpack(data_format, data[offset:offset + read_size]))
        offset += read_size
       # print("offset: " + str(offset))

        # Unpack digitalOutputs
        data_type = udpUnionDigitalOutputs
        data_format = data_type.get_format()
        read_size = struct.calcsize(data_format)
        digitalOutputs = udpUnionDigitalOutputs(*struct.unpack(data_format, data[offset:offset + read_size]))
        offset += read_size
      #  print("read_size udpUnionDigitalOutputs: " + str(read_size))
       # print("offset: " + str(offset))

        
        # Unpack digitalInputs
        data_type = udpUnionDigitalInputs
        data_format = data_type.get_format()
        read_size = struct.calcsize(data_format)
        digitalInputs = udpUnionDigitalInputs(*struct.unpack(data_format, data[offset:offset + read_size]))

       # print("read_size udpUnionDigitalInputs: " + str(read_size))
        offset += read_size
      #  print("offset: " + str(offset))
        #offset -= 5 #6 works for homingState

        # Unpack axes
        num_axes = 10  # Number of axes
        axes = []
        data_type = udpAxisSts
        data_format = data_type.get_format()
        read_size = struct.calcsize(data_format)
       # print("read_size udpAxisSts: " + str(read_size))
        for _ in range(num_axes):
            axis = data_type(*struct.unpack(data_format, data[offset:offset + read_size]))
            offset += read_size
            axes.append(axis)

        # Unpack forceSensors
        num_force_sensors = 4  # Number of force sensors
        forceSensors = []
        data_type = udpForceSensorSts
        data_format = data_type.get_format()
        read_size = struct.calcsize(data_format)
       # print("read_size udpForceSensorSts: " + str(read_size))
        for _ in range(num_force_sensors):
            whatever = struct.unpack(data_format, data[offset:offset + read_size])
            force_sensor = data_type.unpack(data[offset:offset + read_size])
            offset += read_size
            forceSensors.append(force_sensor)

       # print("offset: " + str(offset))

        return udpStatusData(*unpacked_data, workcellSts, digitalOutputs, digitalInputs, axes, forceSensors)


@dataclass(frozen=True)
class udpWorkcellSts:
    packmlMode: int  # 2 bytes
    packmlState: int  #DWORD 4 bytes, unsigned
    alarm: int  #DINT 4 bytes
    warning: int  #DINT 4 bytes

    @staticmethod
    def get_format():
        return '=h I i i'  # 2 bytes, 4 bytes (unsigned), 4 bytes, 4 bytes

    @staticmethod
    def unpack(data):
        format = udpWorkcellSts.get_format()
        return udpWorkcellSts(*struct.unpack(format, data[:struct.calcsize(format)]))


@dataclass(frozen=True)
class udpUnionDigitalInputs:
    #udpInputs: 'udpInputs'
    data: int #LINT, 8 bytes q

    @staticmethod
    def get_format():
        return '=q'  # LINT

    @staticmethod
    def unpack(data):
        format = udpUnionDigitalInputs.get_format()
        return udpUnionDigitalInputs(*struct.unpack(format, data))


@dataclass
class udpAxisSts:
    axisMode: int #UDINT, I
    state: int #INT, 2 bytes, h
    controllerMode: int #USINT, B
    homingState: int #DINT, i
    error: bool #byte, B
    error_id: int #INT, h

    actPosition_mm: float #LREAL, d
    actVelocity_mmps: float
    actAcceleration_mmps2: float
    actTorque_Nm: float
    actMtrCurrent_A: float

    actMtrTemp_degC: float
    targetPosition_mm: float
    targetVelocity_mmps: float
    targetAcceleration_mmps2: float
    targetTorque_Nm: float

    @staticmethod
    def get_format():
        return '=IhBiBh ddddd ddddd'
    
    @staticmethod
    def get_size():
        size = struct.calcsize(udpAxisSts.get_format())
        return size

    @staticmethod
    def unpack(data):
        format = udpAxisSts.get_format()
        size = struct.calcsize(format)
        return udpAxisSts(*struct.unpack(format, data[:udpAxisSts.get_size()]))


@dataclass
class udpForceSensorSts:
    error: bool
    error_id: int #INT, h
    tareActive: bool #BOOL, 1 byte, b
    force: List[float]
    torque: List[float]

    @staticmethod
    def get_format():
        return '=B h b 3d 3d'

    @staticmethod
    def unpack(data):
        format = udpForceSensorSts.get_format()
        unpacked_data = struct.unpack(format, data[:struct.calcsize(format)])
        return udpForceSensorSts(
            unpacked_data[0], unpacked_data[1], unpacked_data[2],
            list(unpacked_data[3:6]), list(unpacked_data[6:])
        )


@dataclass(frozen=True)
class udpOutputs:
    bufferWallLightA1: bool
    bufferWallLightA2: bool
    bufferWallLightA3: bool
    bufferWallLightA4: bool
    bufferWallLightA5: bool
    
    bufferWallLightB1: bool
    bufferWallLightB2: bool
    bufferWallLightB3: bool
    bufferWallLightB4: bool
    bufferWallLightB5: bool
    
    bufferWallLightC1: bool
    bufferWallLightC2: bool
    bufferWallLightC3: bool
    bufferWallLightC4: bool
    bufferWallLightC5: bool
    
    bufferWallLightD1: bool
    bufferWallLightD2: bool
    bufferWallLightD3: bool
    bufferWallLightD4: bool
    bufferWallLightD5: bool
    
    bufferWallLightE1: bool
    bufferWallLightE2: bool
    bufferWallLightE3: bool
    bufferWallLightE4: bool
    bufferWallLightE5: bool
    
    bufferWallLightF1: bool
    bufferWallLightF2: bool
    bufferWallLightF3: bool
    bufferWallLightF4: bool
    bufferWallLightF5: bool
    
    infeedConvZeroDegPL: bool
    infeedConvNinetyDegPL: bool
    
    @staticmethod
    def get_format():
        return '=32?'  # BOOL
    
    @staticmethod
    def unpack(data):
        offset = 0
        
        data_type = udpOutputs
        format = data_type.get_format()
        read_size = struct.calcsize(format)
        unpacked_data = struct.unpack(format, data[offset:offset + read_size])
        offset += read_size
        return udpOutputs(*unpacked_data)


@dataclass(frozen=True)
class udpUnionDigitalOutputs:
    udpOutputs: int = 0 #DINT, 4 bytes, i
    data: int = 0 #LINT, 8 bytes q

    @staticmethod
    def get_format():
        return '=q'  # LINT

    @staticmethod
    def unpack(data):
        format = udpUnionDigitalOutputs.get_format()
        return udpUnionDigitalOutputs(*struct.unpack(format, data))

@dataclass(frozen=True)
class udpInputs:
    infeedConvAdvPB: bool #BOOL, 1 byte, b

    @staticmethod
    def get_format():
        return '=b'  # BOOL

    @staticmethod
    def unpack(data):
        format = udpInputs.get_format()
        return udpInputs(*struct.unpack(format, data[:struct.calcsize(format)]))


def parse_udp_packet(data):
    if len(data) != UDP_STATUS_PACKET_SIZE:
        logging.warning(f"Unexpected packet size: {len(data)} bytes. Expected {UDP_STATUS_PACKET_SIZE} bytes.")
        return None
    else:
        #logging.info(f"packet size: {len(data)} bytes as Expected {PACKET_SIZE} bytes.")
        # Parse the incoming data using the unpack method
        status_data = udpStatusData.unpack(data)

        # Print out key fields from the packet for verification
        '''
        logging.info(f"Timestamp: {status_data.timestamp}")
        logging.info(f"Sys Time UTC (ns): {status_data.sysTimeUTC_ns}")
        logging.info(f"Latency (ns): {status_data.rcToCodeSysLatency_ns}")
        logging.info(f"Schema Version: {status_data.schemaVersion}")
        logging.info(f"PackML Mode: {status_data.workcellSts.packmlMode}")
        logging.info(f"PackML State: {status_data.workcellSts.packmlState}")
        '''

        # Process further data as needed
        for idx, axis in enumerate(status_data.axes):
            #logging.info(f"Axis {idx}: Position (mm): {axis.actPosition_mm}")
            pass

        for idx, sensor in enumerate(status_data.forceSensors):
           #logging.info(f"Force Sensor {idx}: X component (N): {sensor.force[0]}")
           pass

        return status_data