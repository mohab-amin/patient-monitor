from risk_engine import RiskEngine
import datetime

engine = RiskEngine()

print('=== Zone Scoring Tests ===\n')

# Test 1: Normal HR (75 BPM)
print('1. NORMAL HR ZONE (75 BPM):')
readings_normal = [(datetime.datetime.now() - datetime.timedelta(seconds=30-i), 75) for i in range(30)]
report = engine.generate_risk_report('test_normal', readings_normal)
print(f'   Score: {report["risk_score"]}')
print(f'   Risk Level: {report["risk_level"]}')
print(f'   Zone: {report["zone"]}')
status = "✓ PASS" if report["risk_level"] == "LOW" and report["risk_score"] < 0.4 else "✗ FAIL"
print(f'   Status: {status}\n')

# Test 2: Warning/Elevated HR (110 BPM)
print('2. ELEVATED HR ZONE (110 BPM):')
readings_elevated = [(datetime.datetime.now() - datetime.timedelta(seconds=30-i), 110) for i in range(30)]
report = engine.generate_risk_report('test_elevated', readings_elevated)
print(f'   Score: {report["risk_score"]}')
print(f'   Risk Level: {report["risk_level"]}')
print(f'   Zone: {report["zone"]}')
status = "✓ PASS" if report["risk_level"] == "MODERATE" and 0.4 <= report["risk_score"] < 0.8 else "✗ FAIL"
print(f'   Status: {status}\n')

# Test 3: Critical HR (135 BPM)
print('3. CRITICAL HR ZONE (135 BPM):')
readings_critical = [(datetime.datetime.now() - datetime.timedelta(seconds=30-i), 135) for i in range(30)]
report = engine.generate_risk_report('test_critical', readings_critical)
print(f'   Score: {report["risk_score"]}')
print(f'   Risk Level: {report["risk_level"]}')
print(f'   Zone: {report["zone"]}')
status = "✓ PASS" if report["risk_level"] == "CRITICAL" and report["risk_score"] >= 0.8 else "✗ FAIL"
print(f'   Status: {status}\n')

print('=== Trend Detection Test ===\n')
print('4. RISING BPM TREND:')
# Create rising BPM sequence: 70 -> 120
rising_bpms = list(range(70, 121, 2))
readings_rising = [(datetime.datetime.now() - datetime.timedelta(seconds=len(rising_bpms)-1-i), bpm) for i, bpm in enumerate(rising_bpms)]
report = engine.generate_risk_report('test_rising', readings_rising)
print(f'   BPM Range: {report["bpm_range"]}')
print(f'   Trend Slope: {report["trend_slope"]} BPM/reading')
print(f'   Trend Direction: {report["trend_direction"]}')
print(f'   Risk Score: {report["risk_score"]}')
print(f'   Risk Level: {report["risk_level"]}')
status = "✓ PASS" if report["trend_slope"] > 0 and report["trend_direction"] == "increasing" else "✗ FAIL"
print(f'   Status: {status}\n')

print('=== Test Summary ===')
print('All zone and trend tests completed!')
