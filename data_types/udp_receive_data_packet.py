import struct
from dataclasses import dataclass, field
from typing import List


NUM_AXES = 10
NUM_FORCE_SENSORS = 4

@dataclass
class udpWorkcellCmd:
    packmlMode: int = 0  #INT, 2 bytes, h
    packmlCmd: int = 0   #UINT, 2 bytes, H
    eoatGripperGearingMode: int = 0 #DINT, 4 bytes, i

    @staticmethod
    def get_format():
        return '=hHi'

    def pack(self):
        return struct.pack(self.get_format(), self.packmlMode, self.packmlCmd, self.eoatGripperGearingMode)

@dataclass
class udpUnionDigitalOutputs:
    #bits: List[bool] = field(default_factory=lambda: [False] * 32)
    data: int = 0  #LINT, 8 bytes, q

    @staticmethod
    def get_format():
        return '=q'

    def pack(self):
        return struct.pack(self.get_format(), self.data)

@dataclass
class udpAxisCmd:
    axisMode: int = 0  #enumRcAxisMode, UDINT, 4 bytes, I
    position_mm: float = 0.0 #LREAL, 8 bytes, d
    velocity_mmps: float = 0.0 #LREAL, 8 bytes, d
    acceleration_mmps2: float = 0.0 #LREAL, 8 bytes, d
    torque_Nm: float = 0.0 #LREAL, 8 bytes, d

    @staticmethod
    def get_format():
        return '=Idddd'

    def pack(self):
        return struct.pack(self.get_format(), self.axisMode, self.position_mm, self.velocity_mmps, self.acceleration_mmps2, self.torque_Nm)

@dataclass
class UpdReceiveDataPacket:
    timestamp: int = 0      #ULINT, 8 bytes, Q
    sysTimeUTC_ns: int = 0  #LINT, 8 bytes, q
    schemaVersion: int = 0  #INT, 2 bytes, h
    visStepNum: int = 0     #INT;
    visActiveTaskId: int = 0 #INT;

    #workcellCmd: udpWorkcellCmd = field(default_factory=udpWorkcellCmd)
    #digitalOutputs: udpUnionDigitalOutputs = field(default_factory=udpUnionDigitalOutputs)
    #axes: List[udpAxisCmd] = field(default_factory=lambda: [udpAxisCmd() for _ in range(NUM_AXES)])
    #tareForceSensors: List[int] = field(default_factory=lambda: [0] * NUM_FORCE_SENSORS) # Byte array of 3 Bytes, 3B

    @staticmethod
    def get_format():
        return '=Qqhhh'
    
    # @staticmethod
    # def get_format_force_sensor():
    #     return '=B'
    
    # @staticmethod
    # def get_packet_size() -> int:
    #     top_level_size = struct.calcsize(UdpCmdData.get_format())
    #     axis_size = udpAxisCmd.get_format()
    #     force_sensor_size = struct.calcsize(UdpCmdData.get_format_force_sensor())
    #     return top_level_size + udpWorkcellCmd.get_format() + udpUnionDigitalOutputs.get_format() + NUM_AXES * axis_size + force_sensor_size*NUM_FORCE_SENSORS
   
    @staticmethod
    def get_packet_size() -> int:
        top_level_size = struct.calcsize(UpdReceiveDataPacket.get_format())
        return top_level_size

    def pack(self):
        packed_data = struct.pack(self.get_format(), self.timestamp, self.sysTimeUTC_ns, self.schemaVersion, 7, 13)
        #packed_data += self.workcellCmd.pack()
        #packed_data += self.digitalOutputs.pack()
        # if len(self.axes) != NUM_AXES:
        #     raise ValueError(f"Expected {NUM_AXES} axes, but got {len(self.axes)}")
        # for axis in self.axes:
        #     packed_data += axis.pack()

        # if len(self.tareForceSensors) != NUM_FORCE_SENSORS:
        #     raise ValueError(f"Expected {NUM_FORCE_SENSORS} tareForceSensors, but got {len(self.tareForceSensors)}")
        
        # for force_sensor in self.tareForceSensors:
        #     packed_data += struct.pack(UdpCmdData.get_format_force_sensor(), force_sensor)

        return packed_data
