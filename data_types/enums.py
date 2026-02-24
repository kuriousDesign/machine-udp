from enum import IntEnum, Enum

class DeviceCmds(IntEnum):
    NONE = 0
    RESET = 1  # initializes device to idle
    STOP = 2  # takes device from running to idle
    CLEAR = 3  # clears faults
    KILL = 4  # takes device to aborting then killed, holds at killed until cmd is set FALSE
    PAUSE = 5  # pauses the current task
    UNPAUSE = 6  # Unpauses the current task
    START = 7  # go from idle to running
    TAKE_CONTROL = 8  # used to request control over device
    RELEASE_CONTROL = 9  # used to release control over device

# class PackmlState(Enum):
#     ABORTED = "ABORTED"
#     CLEARING = "CLEARING"
#     STOPPED = "STOPPED"
#     RESETTING = "RESETTING"
#     IDLE = "IDLE"
#     STARTING = "STARTING"
#     EXECUTE = "EXECUTE"
#     STOPPING = "STOPPING"

class State(Enum):
    INACTIVE = "INACTIVE"
    IDLE = "IDLE"
    STARTING = "STARTING"
    RUNNING = "RUNNING"
    STOPPING = "STOPPING"

class EnumAxis(IntEnum):
    RobotGantryY = 0
    RobotGantryZ = 1
    BandSeparatorY = 2
    BandSeparatorZ = 3
    BandSeparatorX = 4
    BandSeparatorPitch = 5
    StowInConv = 6
    EoatBlade = 7
    EoatGrasp = 8
    EoatBeltMobile = 9
    EoatBeltStatic = 10
    RetrieveConv = 11
    StoreConv = 12
    RetrieveArm = 13
    StoreArm = 14
    ItemBufferX = 15
    ItemBufferZ1 = 16
    VendConv1 = 17
    VendConv2 = 18
    VendConv3 = 19
    VendConv4 = 20
    ItemBufferZ2 = 21
    undefined = 99

    @classmethod
    def list(cls):
        """Returns a list of all enum members"""
        return list(cls)

    @classmethod
    def names(cls):
        """Returns a list of all enum names"""
        return [member.name for member in cls]

    @classmethod
    def values(cls):
        """Returns a list of all enum values"""
        return [member.value for member in cls]
    
class RcAxisMode(IntEnum):
    NoneMode = 0
    Streaming = 1
    Waypoint = 2
    TorqueAdmit = 3
    waypoint_relative = 4
    homing = 5

class PackmlMode(IntEnum):
    NONE = 0
    MANUAL = 1
    AUTO = 2
    MAINTENANCE = 3

class PackmlState(IntEnum):
    STOPPED = 0x1        # Bit 0
    RESETTING = 0x2      # Bit 1
    IDLE = 0x4           # Bit 2
    STARTING = 0x8       # Bit 3
    EXECUTE = 0x10       # Bit 4
    HOLDING = 0x20       # Bit 5
    HELD = 0x40          # Bit 6
    UNHOLDING = 0x80     # Bit 7
    SUSPENDING = 0x100   # Bit 8
    SUSPENDED = 0x200    # Bit 9
    UNSUSPENDING = 0x400 # Bit 10
    COMPLETING = 0x800   # Bit 11
    COMPLETE = 0x1000    # Bit 12
    STOPPING = 0x2000    # Bit 13
    ABORTING = 0x4000    # Bit 14
    ABORTED = 0x8000     # int value 32768, bit 15
    CLEARING = 0x10000   # Bit 16
    NO = 0x0
    ALL = 0x1FFFF
    INVALID = 0x80000000

    @classmethod
    def get_state_name(cls, value: int) -> str:
        if value in cls._value2member_map_:
            return cls(value).name
        return "UNKNOWN"


class RcPackmlCmd(IntEnum):
    NONE = 0x0
    RESET = 0x1
    START = 0x2
    STOP = 0x4
    HOLD = 0x8
    UNHOLD = 0x10
    SUSPEND = 0x20
    UNSUSPEND = 0x40
    ABORT = 0x80
    CLEAR = 0x100

    @classmethod
    def get_command_name(cls, value: int) -> str:
        return cls._value2member_map_.get(value, "UNKNOWN")