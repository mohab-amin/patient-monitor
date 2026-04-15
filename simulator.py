import random
import datetime

class BPMSimulator:
    """
    Generates fake BPM data for various cardiac scenarios.
    """
    
    @staticmethod
    def stable(duration_seconds=60, base_bpm=75, variance=2):
        """
        Generate stable BPM readings around a baseline.
        
        :param duration_seconds: Duration of simulation in seconds
        :param base_bpm: Baseline BPM value
        :param variance: Maximum variance from baseline
        :return: List of (timestamp, bpm) tuples
        """
        readings = []
        timestamp = datetime.datetime.now()
        for i in range(duration_seconds):
            bpm = base_bpm + random.randint(-variance, variance)
            readings.append((timestamp, bpm))
            timestamp += datetime.timedelta(seconds=1)
        return readings

    @staticmethod
    def gradual_rise(duration_seconds=60, start_bpm=75, end_bpm=120, variance=2):
        """
        Generate BPM readings with a gradual increase over time.
        
        :param duration_seconds: Duration of simulation in seconds
        :param start_bpm: Starting BPM value
        :param end_bpm: Ending BPM value
        :param variance: Maximum variance from the trend line
        :return: List of (timestamp, bpm) tuples
        """
        readings = []
        timestamp = datetime.datetime.now()
        bpm_increment = (end_bpm - start_bpm) / duration_seconds
        for i in range(duration_seconds):
            base_bpm = start_bpm + (bpm_increment * i)
            bpm = base_bpm + random.randint(-variance, variance)
            readings.append((timestamp, int(bpm)))
            timestamp += datetime.timedelta(seconds=1)
        return readings

    @staticmethod
    def sudden_spike(duration_seconds=60, base_bpm=75, spike_bpm=150, spike_at_second=30, variance=2):
        """
        Generate BPM readings with a sudden spike at a specific time.
        
        :param duration_seconds: Duration of simulation in seconds
        :param base_bpm: Normal baseline BPM value
        :param spike_bpm: Peak BPM during spike
        :param spike_at_second: Second at which spike occurs
        :param variance: Maximum variance from the trend line
        :return: List of (timestamp, bpm) tuples
        """
        readings = []
        timestamp = datetime.datetime.now()
        spike_duration = 5  # Spike lasts for 5 seconds
        
        for i in range(duration_seconds):
            if spike_at_second <= i < spike_at_second + spike_duration:
                # During spike: interpolate from base to spike and back
                progress = (i - spike_at_second) / spike_duration
                if progress < 0.5:
                    bpm = base_bpm + (spike_bpm - base_bpm) * (progress * 2)
                else:
                    bpm = spike_bpm - (spike_bpm - base_bpm) * ((progress - 0.5) * 2)
            else:
                bpm = base_bpm
            
            bpm += random.randint(-variance, variance)
            readings.append((timestamp, int(bpm)))
            timestamp += datetime.timedelta(seconds=1)
        
        return readings


if __name__ == "__main__":
    # Example usage
    print("Stable scenario (first 5 readings):")
    stable = BPMSimulator.stable(duration_seconds=10)
    for ts, bpm in stable[:5]:
        print(f"  {ts.strftime('%H:%M:%S')} - {bpm} BPM")
    
    print("\nGradual rise scenario (first 5 readings):")
    rise = BPMSimulator.gradual_rise(duration_seconds=10)
    for ts, bpm in rise[:5]:
        print(f"  {ts.strftime('%H:%M:%S')} - {bpm} BPM")
    
    print("\nSudden spike scenario (readings around spike):")
    spike = BPMSimulator.sudden_spike(duration_seconds=40, spike_at_second=15)
    for ts, bpm in spike[13:18]:
        print(f"  {ts.strftime('%H:%M:%S')} - {bpm} BPM")
