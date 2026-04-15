from alert_system import AlertSystem
from risk_engine import RiskEngine
import datetime
import time

print("="*70)
print("ALERT SYSTEM TEST SUITE")
print("="*70 + "\n")

alert_sys = AlertSystem(cooldown_seconds=3)
engine = RiskEngine()

# ===== TEST 1: Alert Triggers on CRITICAL =====
print("TEST 1: Alert Triggers Correctly on CRITICAL Severity")
print("-" * 70)

# Create CRITICAL reading (150 BPM)
critical_readings = [(datetime.datetime.now() - datetime.timedelta(seconds=30-i), 150) for i in range(30)]
critical_report = engine.generate_risk_report('patient_CRITICAL', critical_readings)

print(f"\nReport Risk Level: {critical_report['risk_level']}")
print(f"Report Risk Score: {critical_report['risk_score']}")
print(f"\nAttempting to fire alert...")

result = alert_sys.fire_alert('patient_CRITICAL', critical_report)
print(f"\n✓ TEST 1 RESULT: Alert fired = {result}")
if result:
    print("✓ PASS: Alert successfully triggered on CRITICAL severity\n")
else:
    print("✗ FAIL: Alert should have fired\n")

# ===== TEST 2: Cooldown Silences Duplicate Alerts =====
print("="*70)
print("TEST 2: Cooldown Prevents Alert Spam")
print("-" * 70)

print(f"\nCooldown timer: {alert_sys.cooldown_seconds} seconds")
print(f"First alert fired at: {alert_sys.last_alert_time['patient_CRITICAL'].strftime('%H:%M:%S')}\n")

print("Attempting to fire alert again IMMEDIATELY...")
result_immediate = alert_sys.fire_alert('patient_CRITICAL', critical_report)
print(f"\n✓ Second alert attempt result: {result_immediate}")
if not result_immediate:
    print("✓ PASS: Alert correctly silenced by cooldown\n")
else:
    print("✗ FAIL: Alert should have been blocked by cooldown\n")

# ===== TEST 3: Cooldown Duration Check =====
print("="*70)
print("TEST 3: Verify Cooldown Duration")
print("-" * 70)

stats = alert_sys.get_alert_stats('patient_CRITICAL')
print(f"\nCooldown Remaining: {stats['cooldown_remaining']:.1f} seconds")
print(f"Time Since Last Alert: {stats['time_since_last_alert']:.3f} seconds")
print(f"Should allow alert after: {stats['cooldown_remaining']:.1f} seconds")

if stats['cooldown_remaining'] > 0:
    print(f"\n⏳ Waiting for cooldown to expire ({stats['cooldown_remaining']:.1f}s)...")
    time.sleep(stats['cooldown_remaining'] + 0.5)
    print("⏱️ Cooldown expired!\n")
    
    # Try to fire again
    print("Attempting to fire alert again after cooldown...")
    result_after_cooldown = alert_sys.fire_alert('patient_CRITICAL', critical_report)
    
    print(f"\n✓ Alert after cooldown: {result_after_cooldown}")
    if result_after_cooldown:
        print("✓ PASS: Alert successfully fired after cooldown expired\n")
    else:
        print("✗ FAIL: Alert should have fired after cooldown\n")

# ===== TEST 4: Non-Critical Alert (Should Not Fire) =====
print("="*70)
print("TEST 4: Non-Critical Report Should NOT Fire Alert")
print("-" * 70)

normal_readings = [(datetime.datetime.now() - datetime.timedelta(seconds=30-i), 75) for i in range(30)]
normal_report = engine.generate_risk_report('patient_NORMAL', normal_readings)

print(f"\nReport Risk Level: {normal_report['risk_level']}")
print(f"Report Risk Score: {normal_report['risk_score']}")
print(f"\nAttempting to fire alert...")

result_normal = alert_sys.fire_alert('patient_NORMAL', normal_report)
print(f"\n✓ TEST 4 RESULT: Alert fired = {result_normal}")
if not result_normal:
    print("✓ PASS: Alert correctly NOT fired for non-critical report\n")
else:
    print("✗ FAIL: Alert should NOT fire for non-critical\n")

# ===== SUMMARY =====
print("="*70)
print("TEST SUMMARY")
print("="*70)

summary = alert_sys.get_all_alerts_summary()
print(f"\nTotal Patients Alerted: {summary['total_patients_alerted']}")
print(f"Total Alerts Fired: {summary['total_alert_count']}")
print(f"\nDetailed Alert History:")
for patient_id, stats in summary['patient_alerts'].items():
    print(f"  {patient_id}:")
    print(f"    - Total alerts: {stats['total_alerts']}")
    print(f"    - Last alert: {stats['last_alert_time'].strftime('%H:%M:%S') if stats['last_alert_time'] else 'Never'}")
    print(f"    - Cooldown remaining: {stats['cooldown_remaining']:.1f}s")

print("\n" + "="*70)
print("✓ ALL TESTS COMPLETED")
print("="*70)
