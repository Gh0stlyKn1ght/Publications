"""Native DDS keyed state example for chapter 06B. Private lab only."""
import argparse
import time
from dataclasses import dataclass
from cyclonedds.domain import DomainParticipant
from cyclonedds.idl import IdlStruct
from cyclonedds.idl.annotations import key
from cyclonedds.topic import Topic
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader
from cyclonedds.util import duration

@dataclass
class BatteryState(IdlStruct):
    robot_id: int
    key("robot_id")
    voltage: float
    sequence: int

def main():
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["read","write"])
    a=p.parse_args()
    participant=DomainParticipant(18)
    topic=Topic(participant,"YardBattery",BatteryState)
    try:
        if a.role=="write":
            writer=DataWriter(participant,topic)
            i=0
            while True:
                robot_id=1+i%2
                sample=BatteryState(robot_id, 12.0+robot_id/10, i//2)
                writer.write(sample)
                print(sample,flush=True)
                time.sleep(.5)
                i+=1
        else:
            reader=DataReader(participant,topic)
            for sample in reader.take_iter(timeout=duration(seconds=30)):
                if isinstance(sample, BatteryState):
                    print(sample,flush=True)
    except KeyboardInterrupt:
        pass

if __name__=="__main__":
    main()
