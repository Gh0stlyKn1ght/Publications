"""Native DDS demonstration. Run only in a private VM.
Python Cyclone DDS binding required; see chapter 02."""
import argparse
import time
from dataclasses import dataclass
from cyclonedds.domain import DomainParticipant
from cyclonedds.idl import IdlStruct
from cyclonedds.topic import Topic
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader
from cyclonedds.util import duration

@dataclass
class YardSample(IdlStruct):
    sequence: int
    state: str

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("role", choices=("read", "write"))
    parser.add_argument("--domain", type=int, default=18)
    args = parser.parse_args()
    participant = DomainParticipant(args.domain)
    topic = Topic(participant, "YardNative", YardSample)
    try:
        if args.role == "write":
            writer = DataWriter(participant, topic)
            seq = 0
            while True:
                seq += 1
                writer.write(YardSample(seq, "battery_ok"))
                print(f"sent {seq}", flush=True)
                time.sleep(0.5)
        else:
            reader = DataReader(participant, topic)
            for sample in reader.take_iter(timeout=duration(seconds=30)):
                print(sample, flush=True)
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()
