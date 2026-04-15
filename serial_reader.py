import serial
import serial.tools.list_ports
import datetime
import time
from simulator import BPMSimulator

class SerialBPMReader:
    """
    Reads BPM data from Arduino via USB serial connection.
    Falls back to simulator if Arduino is not available.
    """
    
    def __init__(self, baudrate=9600, timeout=1):
        """
        Initialize the serial reader.
        
        :param baudrate: Serial communication speed (default 9600)
        :param timeout: Serial read timeout in seconds
        """
        self.baudrate = baudrate
        self.timeout = timeout
        self.serial_port = None
        self.using_simulator = False
        self.simulator_data = None
        self.simulator_index = 0
        
        # Try to connect to Arduino
        self._initialize_connection()
    
    def _find_arduino_port(self):
        """
        Auto-detect Arduino COM port.
        
        :return: Arduino COM port or None if not found
        """
        ports = serial.tools.list_ports.comports()
        for port in ports:
            if 'Arduino' in port.description or 'CH340' in port.description or 'USB' in port.description:
                return port.device
        return None
    
    def _initialize_connection(self):
        """
        Attempt to connect to Arduino. Falls back to simulator if unsuccessful.
        """
        try:
            arduino_port = self._find_arduino_port()
            if arduino_port is None:
                raise Exception("No Arduino detected")
            
            self.serial_port = serial.Serial(arduino_port, self.baudrate, timeout=self.timeout)
            time.sleep(2)  # Wait for Arduino to initialize
            print(f"Connected to Arduino on {arduino_port}")
        except Exception as e:
            print(f"Arduino connection failed: {e}")
            print("Falling back to BPM simulator...")
            self.using_simulator = True
            # Pre-generate data from stable scenario as default
            self.simulator_data = BPMSimulator.stable(duration_seconds=300)
            self.simulator_index = 0
    
    def read_bpm(self):
        """
        Read a single BPM value from Arduino or simulator.
        
        :return: (timestamp, bpm) tuple
        """
        if self.using_simulator:
            return self._read_from_simulator()
        else:
            return self._read_from_arduino()
    
    def _read_from_arduino(self):
        """
        Read BPM value from Arduino serial port.
        
        :return: (timestamp, bpm) tuple
        """
        try:
            if self.serial_port and self.serial_port.in_waiting:
                line = self.serial_port.readline().decode('utf-8').strip()
                if line:
                    try:
                        bpm = int(line)
                        return (datetime.datetime.now(), bpm)
                    except ValueError:
                        # Invalid data, skip
                        return None
        except Exception as e:
            print(f"Serial read error: {e}")
            # Fall back to simulator
            self._fallback_to_simulator()
            return self._read_from_simulator()
        
        return None
    
    def _read_from_simulator(self):
        """
        Read BPM value from pre-generated simulator data.
        
        :return: (timestamp, bpm) tuple
        """
        if self.simulator_data is None:
            self.simulator_data = BPMSimulator.stable(duration_seconds=300)
            self.simulator_index = 0
        
        if self.simulator_index >= len(self.simulator_data):
            # Loop back to start of data
            self.simulator_index = 0
        
        reading = self.simulator_data[self.simulator_index]
        self.simulator_index += 1
        return reading
    
    def _fallback_to_simulator(self):
        """
        Fallback to simulator mode if Arduino connection fails during operation.
        """
        if not self.using_simulator:
            print("Connection lost. Switching to simulator...")
            self.using_simulator = True
            self.simulator_data = BPMSimulator.stable(duration_seconds=300)
            self.simulator_index = 0
    
    def use_scenario(self, scenario_name):
        """
        Switch to a specific simulator scenario.
        
        :param scenario_name: 'stable', 'gradual_rise', or 'sudden_spike'
        """
        if scenario_name == 'stable':
            self.simulator_data = BPMSimulator.stable()
        elif scenario_name == 'gradual_rise':
            self.simulator_data = BPMSimulator.gradual_rise()
        elif scenario_name == 'sudden_spike':
            self.simulator_data = BPMSimulator.sudden_spike()
        
        self.simulator_index = 0
        self.using_simulator = True
        print(f"Using simulator scenario: {scenario_name}")
    
    def close(self):
        """
        Close the serial connection if open.
        """
        if self.serial_port:
            self.serial_port.close()
            print("Serial connection closed")
    
    def get_status(self):
        """
        Get connection status.
        
        :return: Dictionary with status information
        """
        return {
            'using_simulator': self.using_simulator,
            'port': self.serial_port.port if self.serial_port else None,
            'baudrate': self.baudrate
        }


if __name__ == "__main__":
    # Example usage
    reader = SerialBPMReader()
    print(f"Status: {reader.get_status()}\n")
    
    print("Reading 10 BPM values:")
    for i in range(10):
        reading = reader.read_bpm()
        if reading:
            ts, bpm = reading
            print(f"  {i+1}. {ts.strftime('%H:%M:%S')} - {bpm} BPM")
    
    reader.close()
