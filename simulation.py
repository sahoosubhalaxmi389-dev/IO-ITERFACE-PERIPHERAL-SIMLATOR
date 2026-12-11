"""
simulation.py
Core logic for the I/O Interface and Peripheral Controller Simulator.

Design assumption:
- The simulated peripheral is a printer.
- STATUS = BUSY (0) or READY (1).
- DATA_REGISTER stores the character/string waiting to be transferred.
- The CPU uses polling: it repeatedly reads STATUS until READY.
- A simple handshake follows the transfer: the printer acknowledges receipt.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class IORegisters:
    status: str = "READY"
    data: str = ""


@dataclass
class PrinterPeripheral:
    received_data: List[str] = field(default_factory=list)

    def receive(self, data: str) -> str:
        self.received_data.append(data)
        return f'Printer received: "{data}"'


class IOSimulator:
    def __init__(self):
        self.registers = IORegisters()
        self.peripheral = PrinterPeripheral()
        self.trace: List[str] = []
        self.pending_data = ""
        self.busy_cycles_remaining = 0
        self.phase = "IDLE"
        self.transfer_complete = False
        self.poll_count = 0

    def reset(self):
        self.registers = IORegisters()
        self.peripheral = PrinterPeripheral()
        self.trace = []
        self.pending_data = ""
        self.busy_cycles_remaining = 0
        self.phase = "IDLE"
        self.transfer_complete = False
        self.poll_count = 0
        self._log("Simulator reset. Device status = READY.")

    def _log(self, message: str):
        self.trace.append(message)

    def start_transfer(self, data: str, busy_cycles: int = 2):
        data = data.strip()
        if not data:
            raise ValueError("Enter some data before starting the transfer.")
        if self.phase not in ("IDLE", "COMPLETE"):
            raise RuntimeError("A transfer is already in progress. Complete or reset it first.")

        self.pending_data = data
        self.busy_cycles_remaining = max(0, int(busy_cycles))
        self.poll_count = 0
        self.transfer_complete = False
        self.registers.data = ""
        self.registers.status = "BUSY" if self.busy_cycles_remaining else "READY"
        self.phase = "POLLING"
        self._log(f'CPU requests transfer of "{data}".')
        self._log(f"Peripheral status set to {self.registers.status}.")
        self._log("CPU begins polling the status register.")

    def step(self) -> str:
        """Perform one CPU/peripheral simulation step and return its description."""
        if self.phase == "IDLE":
            return "No transfer started. Enter data and press Start."
        if self.phase == "COMPLETE":
            return "Transfer already complete. Press Reset or start another transfer."

        if self.phase == "POLLING":
            self.poll_count += 1
            self._log(
                f"Step {self.poll_count}: CPU reads STATUS = {self.registers.status}."
            )
            if self.registers.status == "BUSY":
                if self.busy_cycles_remaining > 0:
                    self.busy_cycles_remaining -= 1
                if self.busy_cycles_remaining == 0:
                    self.registers.status = "READY"
                    self._log("Peripheral becomes READY.")
                else:
                    self._log("Device is BUSY. CPU waits and polls again.")
                return self.trace[-1]
            self.phase = "WRITE"
            self._log("Device is READY. CPU can write to the data register.")
            return self.trace[-1]

        if self.phase == "WRITE":
            self.registers.data = self.pending_data
            self.registers.status = "BUSY"
            self._log(f'CPU writes "{self.registers.data}" into DATA register.')
            self._log("STATUS changes to BUSY while the peripheral processes the data.")
            self.phase = "ACK"
            return self.trace[-2]

        if self.phase == "ACK":
            acknowledgement = self.peripheral.receive(self.registers.data)
            self._log(acknowledgement)
            self.registers.status = "READY"
            self._log("Peripheral sends acknowledgement. STATUS changes to READY.")
            self._log("Handshake successful. Data transfer completed.")
            self.phase = "COMPLETE"
            self.transfer_complete = True
            return self.trace[-1]

        return "Unknown simulation state."

    def run_to_completion(self, max_steps: int = 100):
        """Run the simulation until complete; returns the new trace entries."""
        start_index = len(self.trace)
        steps = 0
        while self.phase not in ("IDLE", "COMPLETE") and steps < max_steps:
            self.step()
            steps += 1
        if steps >= max_steps and self.phase != "COMPLETE":
            self._log("Stopped: maximum step limit reached.")
        return self.trace[start_index:]

    def get_state(self):
        return {
            "status": self.registers.status,
            "data": self.registers.data or "(empty)",
            "phase": self.phase,
            "poll_count": self.poll_count,
            "received": list(self.peripheral.received_data),
            "complete": self.transfer_complete,
        }


def run_basic_tests():
    """Small checks that can be run from the command line."""
    sim = IOSimulator()
    sim.start_transfer("TEST", busy_cycles=2)
    sim.run_to_completion()
    assert sim.transfer_complete
    assert sim.peripheral.received_data == ["TEST"]
    assert sim.registers.status == "READY"

    sim.reset()
    sim.start_transfer("READY TEST", busy_cycles=0)
    sim.run_to_completion()
    assert sim.transfer_complete
    assert sim.peripheral.received_data == ["READY TEST"]
    return "All basic tests passed."


if __name__ == "__main__":
    print(run_basic_tests())
