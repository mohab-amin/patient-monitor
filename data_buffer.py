import collections
import datetime

class DataBuffer:
    """
    A rolling window buffer that stores the last 30 BPM readings with timestamps for each patient.
    """
    def __init__(self):
        self.buffers = {}  # patient_id -> deque of (timestamp, bpm)

    def add_reading(self, patient_id, bpm):
        """
        Add a new BPM reading for a patient.
        
        :param patient_id: Unique identifier for the patient
        :param bpm: Beats per minute reading
        """
        if patient_id not in self.buffers:
            self.buffers[patient_id] = collections.deque(maxlen=30)
        self.buffers[patient_id].append((datetime.datetime.now(), bpm))

    def get_readings(self, patient_id):
        """
        Get the list of (timestamp, bpm) tuples for a patient.
        
        :param patient_id: Unique identifier for the patient
        :return: List of tuples [(timestamp, bpm), ...]
        """
        return list(self.buffers.get(patient_id, []))