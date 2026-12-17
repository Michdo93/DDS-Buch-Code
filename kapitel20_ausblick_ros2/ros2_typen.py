"""Der ROS-2-Nachrichtentyp std_msgs/msg/String, nachgebaut für reines Cyclone DDS.

ROS 2 legt seine Topics mit dem Präfix "rt/" an und benennt die Typen nach dem
Schema <paket>::msg::dds_::<Typ>_ – so finden sich beide Welten im selben Netz.
"""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct


@dataclass
class String_(IdlStruct, typename="std_msgs::msg::dds_::String_"):
    data: str
