I/O Interface and Peripheral Controller Simulator
===================================================

FILES
-----
main.py       Starts the application.
gui.py        Tkinter graphical user interface.
simulation.py Register model, CPU polling, printer peripheral, handshake,
              timing trace, and basic tests.

REQUIREMENTS
------------
- Python 3
- Tkinter (usually included with standard Python on Windows)

HOW TO RUN
----------
1. Keep all three .py files in the same folder.
2. Open that folder in VS Code.
3. Open the VS Code terminal in that folder.
4. Run: python main.py

HOW TO USE
----------
1. Enter text in "Data to send".
2. Choose the number of initial busy cycles.
3. Press "Start Transfer".
4. Press "Next Step" to observe each CPU/device action, or "Run All"
   to complete the transfer automatically.
5. Watch the STATUS register, DATA register, printer output and timing trace.
6. Press Reset to clear the simulation.

TEST THE CORE LOGIC
-------------------
Run: python simulation.py
Expected output: All basic tests passed.

DESIGN ASSUMPTIONS
------------------
The brief does not specify a particular peripheral, register bit layout or
timing values. This implementation uses a simulated printer and simple
textual STATUS values READY and BUSY. The busy-cycle count is a configurable
teaching parameter, not a real hardware timing measurement.

SIMULATION FLOW
---------------
CPU requests transfer
       |
       v
CPU reads STATUS register (polling)
       |
   BUSY? ---- Yes ---> wait and check again
       |
       No (READY)
       v
CPU writes data to DATA register
       |
       v
Printer receives data and acknowledges (handshake)
       |
       v
STATUS returns to READY; transfer complete
