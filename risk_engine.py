import statistics
from typing import List, Tuple
import datetime

class RiskEngine:
    """
    Cardiac risk scoring engine that evaluates BPM readings based on:
    - Heart rate zones
    - Trend slope analysis
    - Sustained abnormality bonuses
    """
    
    # HR zone thresholds (BPM)
    HR_ZONES = {
        'resting': (30, 60),
        'normal': (60, 100),
        'elevated': (100, 120),
        'high': (120, 140),
        'critical': (140, 250)
    }
    
    # Base risk scores for each zone
    ZONE_RISK_SCORES = {
        'resting': 0.2,      # Low risk, normal
        'normal': 0.3,       # Very low risk
        'elevated': 0.5,     # Moderate risk
        'high': 0.8,         # High risk
        'critical': 1.0      # Critical risk
    }
    
    def __init__(self):
        self.patient_history = {}  # patient_id -> list of risk scores
    
    def classify_hr_zone(self, bpm: int) -> str:
        """
        Classify BPM into a heart rate zone.
        
        :param bpm: Beats per minute
        :return: Zone name
        """
        for zone, (low, high) in self.HR_ZONES.items():
            if low <= bpm <= high:
                return zone
        return 'critical'  # Default to critical if out of range
    
    def calculate_trend_slope(self, readings: List[Tuple[datetime.datetime, int]]) -> float:
        """
        Calculate trend slope from BPM readings (change per reading).
        
        :param readings: List of (timestamp, bpm) tuples
        :return: Trend slope (BPM change per reading, positive=increasing)
        """
        if len(readings) < 2:
            return 0.0
        
        bpms = [bpm for _, bpm in readings]
        # Simple linear regression: fit line to BPM values
        n = len(bpms)
        x_values = list(range(n))
        
        mean_x = statistics.mean(x_values)
        mean_y = statistics.mean(bpms)
        
        numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(x_values, bpms))
        denominator = sum((x - mean_x) ** 2 for x in x_values)
        
        if denominator == 0:
            return 0.0
        
        slope = numerator / denominator
        return slope
    
    def detect_sustained_abnormality(self, readings: List[Tuple[datetime.datetime, int]]) -> Tuple[bool, float]:
        """
        Detect if abnormal readings are sustained over time.
        
        :param readings: List of (timestamp, bpm) tuples
        :return: (is_sustained, bonus_multiplier)
        """
        if len(readings) < 3:
            return False, 1.0
        
        bpms = [bpm for _, bpm in readings]
        abnormal_count = sum(1 for bpm in bpms if bpm < 60 or bpm > 100)
        abnormal_ratio = abnormal_count / len(bpms)
        
        # If more than 50% of readings are abnormal, it's sustained
        if abnormal_ratio > 0.5:
            # Bonus multiplier increases with sustained abnormality
            bonus = 1.0 + (abnormal_ratio * 0.5)  # Up to 1.5x multiplier
            return True, bonus
        
        return False, 1.0
    
    def calculate_risk_score(self, readings: List[Tuple[datetime.datetime, int]]) -> float:
        """
        Calculate overall risk score for a patient based on recent readings.
        
        :param readings: List of (timestamp, bpm) tuples (typically last 30)
        :return: Risk score (0.0 - 1.0+, where 1.0 is critical)
        """
        if not readings:
            return 0.0
        
        # Get most recent BPM
        _, latest_bpm = readings[-1]
        latest_zone = self.classify_hr_zone(latest_bpm)
        base_score = self.ZONE_RISK_SCORES[latest_zone]
        
        # Analyze trend
        trend_slope = self.calculate_trend_slope(readings)
        trend_penalty = min(trend_slope * 0.02, 0.3)  # Increasing BPM adds risk
        
        # Detect sustained abnormality
        is_sustained, abnormality_bonus = self.detect_sustained_abnormality(readings)
        
        # Calculate final score
        final_score = (base_score + trend_penalty) * abnormality_bonus
        
        return round(final_score, 3)
    
    def generate_risk_report(self, patient_id: str, readings: List[Tuple[datetime.datetime, int]]) -> dict:
        """
        Generate a detailed risk report for a patient.
        
        :param patient_id: Patient identifier
        :param readings: List of (timestamp, bpm) tuples
        :return: Dictionary with risk assessment details
        """
        if not readings:
            return {'error': 'No readings available'}
        
        bpms = [bpm for _, bpm in readings]
        latest_bpm = bpms[-1]
        
        # Calculate metrics
        risk_score = self.calculate_risk_score(readings)
        trend_slope = self.calculate_trend_slope(readings)
        is_sustained, abnormality_bonus = self.detect_sustained_abnormality(readings)
        
        # Risk level classification
        if risk_score < 0.4:
            risk_level = 'LOW'
        elif risk_score < 0.6:
            risk_level = 'MODERATE'
        elif risk_score < 0.8:
            risk_level = 'HIGH'
        else:
            risk_level = 'CRITICAL'
        
        report = {
            'patient_id': patient_id,
            'risk_score': risk_score,
            'risk_level': risk_level,
            'latest_bpm': latest_bpm,
            'zone': self.classify_hr_zone(latest_bpm),
            'mean_bpm': round(statistics.mean(bpms), 1),
            'bpm_range': f"{min(bpms)}-{max(bpms)}",
            'trend_slope': round(trend_slope, 2),
            'trend_direction': 'increasing' if trend_slope > 1 else 'decreasing' if trend_slope < -1 else 'stable',
            'sustained_abnormality': is_sustained,
            'abnormality_bonus': round(abnormality_bonus, 2),
            'readings_count': len(readings),
            'timestamp': readings[-1][0]
        }
        
        # Store history
        if patient_id not in self.patient_history:
            self.patient_history[patient_id] = []
        self.patient_history[patient_id].append(risk_score)
        
        return report
    
    def get_risk_trend(self, patient_id: str) -> dict:
        """
        Get historical risk trend for a patient.
        
        :param patient_id: Patient identifier
        :return: Dictionary with trend information
        """
        if patient_id not in self.patient_history or len(self.patient_history[patient_id]) < 2:
            return {'error': 'Insufficient history'}
        
        scores = self.patient_history[patient_id]
        recent_scores = scores[-10:]  # Last 10 scores
        
        return {
            'patient_id': patient_id,
            'recent_scores': recent_scores,
            'current_score': scores[-1],
            'highest_score': max(scores),
            'average_score': round(statistics.mean(scores), 3),
            'score_trend': 'worsening' if scores[-1] > scores[-2] else 'improving' if scores[-1] < scores[-2] else 'stable'
        }


if __name__ == "__main__":
    # Example usage
    from simulator import BPMSimulator
    
    print("=== Risk Engine Test ===\n")
    
    engine = RiskEngine()
    
    # Test 1: Stable scenario (low risk)
    print("1. STABLE SCENARIO (Low Risk):")
    stable_readings = BPMSimulator.stable(duration_seconds=30)
    report = engine.generate_risk_report('patient_001', stable_readings)
    for key, value in report.items():
        print(f"   {key}: {value}")
    
    print("\n2. GRADUAL RISE SCENARIO (Increasing Risk):")
    rise_readings = BPMSimulator.gradual_rise(duration_seconds=30)
    report = engine.generate_risk_report('patient_002', rise_readings)
    for key, value in report.items():
        print(f"   {key}: {value}")
    
    print("\n3. SUDDEN SPIKE SCENARIO (Spike Risk):")
    spike_readings = BPMSimulator.sudden_spike(duration_seconds=40, spike_at_second=15)
    report = engine.generate_risk_report('patient_003', spike_readings)
    for key, value in report.items():
        print(f"   {key}: {value}")
