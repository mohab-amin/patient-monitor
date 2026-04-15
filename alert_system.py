import datetime
from typing import Dict

class AlertSystem:
    """
    Alert system that fires console alerts on CRITICAL risk levels.
    Includes cooldown mechanism to prevent alert spam.
    """
    
    # Cooldown period in seconds between alerts for the same patient
    DEFAULT_COOLDOWN = 60
    
    def __init__(self, cooldown_seconds=DEFAULT_COOLDOWN):
        """
        Initialize the alert system.
        
        :param cooldown_seconds: Minimum seconds between alerts for same patient
        """
        self.cooldown_seconds = cooldown_seconds
        self.last_alert_time: Dict[str, datetime.datetime] = {}
        self.alert_count: Dict[str, int] = {}
    
    def should_alert(self, patient_id: str) -> bool:
        """
        Check if enough time has passed to send a new alert for this patient.
        
        :param patient_id: Patient identifier
        :return: True if alert should be sent, False if on cooldown
        """
        now = datetime.datetime.now()
        
        if patient_id not in self.last_alert_time:
            return True
        
        time_since_last = (now - self.last_alert_time[patient_id]).total_seconds()
        return time_since_last >= self.cooldown_seconds
    
    def fire_alert(self, patient_id: str, risk_report: dict) -> bool:
        """
        Fire an alert if conditions are met (CRITICAL + cooldown passed).
        
        :param patient_id: Patient identifier
        :param risk_report: Risk report dictionary from RiskEngine
        :return: True if alert was fired, False if on cooldown or not critical
        """
        # Only alert on CRITICAL risk level
        if risk_report.get('risk_level') != 'CRITICAL':
            return False
        
        # Check cooldown
        if not self.should_alert(patient_id):
            suppressed_count = (datetime.datetime.now() - self.last_alert_time[patient_id]).total_seconds()
            return False
        
        # Fire the alert
        self._send_alert(patient_id, risk_report)
        
        # Update tracking
        self.last_alert_time[patient_id] = datetime.datetime.now()
        self.alert_count[patient_id] = self.alert_count.get(patient_id, 0) + 1
        
        return True
    
    def _send_alert(self, patient_id: str, risk_report: dict):
        """
        Send the actual alert to console.
        
        :param patient_id: Patient identifier
        :param risk_report: Risk report dictionary
        """
        timestamp = datetime.datetime.now().strftime('%H:%M:%S')
        
        # Build alert message
        alert_msg = f"""
╔══════════════════════════════════════════════════════════════╗
║                    🚨 CRITICAL ALERT 🚨                    ║
╚══════════════════════════════════════════════════════════════╝
  Timestamp:        {timestamp}
  Patient ID:       {patient_id}
  Risk Score:       {risk_report.get('risk_score')} (CRITICAL)
  Current BPM:      {risk_report.get('latest_bpm')} ({risk_report.get('zone')})
  Mean BPM:         {risk_report.get('mean_bpm')}
  BPM Range:        {risk_report.get('bpm_range')}
  Trend:            {risk_report.get('trend_direction')} (slope: {risk_report.get('trend_slope')})
  Sustained Abnorm: {risk_report.get('sustained_abnormality')}
  Readings Count:   {risk_report.get('readings_count')}
════════════════════════════════════════════════════════════════
"""
        print(alert_msg)
    
    def get_alert_stats(self, patient_id: str) -> dict:
        """
        Get alert statistics for a patient.
        
        :param patient_id: Patient identifier
        :return: Dictionary with alert stats
        """
        last_alert = self.last_alert_time.get(patient_id)
        alert_count = self.alert_count.get(patient_id, 0)
        
        return {
            'patient_id': patient_id,
            'total_alerts': alert_count,
            'last_alert_time': last_alert,
            'time_since_last_alert': (datetime.datetime.now() - last_alert).total_seconds() if last_alert else None,
            'cooldown_remaining': max(0, self.cooldown_seconds - ((datetime.datetime.now() - last_alert).total_seconds() if last_alert else 0))
        }
    
    def reset_cooldown(self, patient_id: str):
        """
        Manually reset cooldown for a patient (emergency override).
        
        :param patient_id: Patient identifier
        """
        if patient_id in self.last_alert_time:
            del self.last_alert_time[patient_id]
    
    def get_all_alerts_summary(self) -> dict:
        """
        Get summary of all patient alerts.
        
        :return: Dictionary with all alert information
        """
        return {
            'total_patients_alerted': len(self.alert_count),
            'total_alert_count': sum(self.alert_count.values()),
            'patient_alerts': {
                pid: self.get_alert_stats(pid) 
                for pid in self.alert_count.keys()
            }
        }


if __name__ == "__main__":
    # Example usage
    from risk_engine import RiskEngine
    import time
    
    print("=== Alert System Test ===\n")
    
    alert_sys = AlertSystem(cooldown_seconds=5)
    engine = RiskEngine()
    
    # Create a critical reading
    import datetime as dt
    critical_readings = [(dt.datetime.now() - dt.timedelta(seconds=30-i), 150) for i in range(30)]
    critical_report = engine.generate_risk_report('patient_001', critical_readings)
    
    print("Test 1: Fire first CRITICAL alert")
    result1 = alert_sys.fire_alert('patient_001', critical_report)
    print(f"Alert fired: {result1}\n")
    
    print("Test 2: Try to fire again immediately (should be on cooldown)")
    result2 = alert_sys.fire_alert('patient_001', critical_report)
    print(f"Alert fired: {result2}")
    print(f"Reason: On cooldown\n")
    
    print("Test 3: Create non-critical report (should not alert)")
    normal_readings = [(dt.datetime.now() - dt.timedelta(seconds=30-i), 75) for i in range(30)]
    normal_report = engine.generate_risk_report('patient_002', normal_readings)
    result3 = alert_sys.fire_alert('patient_002', normal_report)
    print(f"Alert fired: {result3}")
    print(f"Reason: Risk level is {normal_report.get('risk_level')}, not CRITICAL\n")
    
    print("Test 4: Alert Statistics")
    stats = alert_sys.get_alert_stats('patient_001')
    print(f"Patient 001 Stats:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print(f"\nAll Alerts Summary:")
    summary = alert_sys.get_all_alerts_summary()
    for key, value in summary.items():
        print(f"  {key}: {value}")
