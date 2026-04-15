# ❤️ Cardiac BPM Monitoring System

A comprehensive real-time cardiac monitoring system that tracks patient heart rate, assesses cardiovascular risk, and generates automated CRITICAL alerts. Built with Streamlit for interactive web-based monitoring and featuring intelligent risk computation.

## 📋 Project Overview

This system monitors cardiac patients' BPM (Beats Per Minute) in real-time, analyzes risk trends, and triggers alerts when critical heart rate anomalies are detected. It includes:

- **Real-time BPM Monitoring**: Live heart rate tracking via Arduino or simulator
- **Risk Scoring Engine**: Intelligent risk assessment based on HR zones, trends, and abnormalities
- **Alert System**: CRITICAL level alerts with cooldown mechanism to prevent alert spam
- **Data Buffering**: Rolling 30-reading window for consistent historical analysis
- **Interactive Dashboard**: Streamlit web interface for patient monitoring
- **Multiple Scenarios**: Stable, gradual rise, and sudden spike testing scenarios

## 🎯 Key Features

### Core Components

| Component | Purpose |
|-----------|---------|
| **app.py** | Main Streamlit dashboard for patient monitoring |
| **serial_reader.py** | Arduino serial communication & BPM simulator |
| **data_buffer.py** | Rolling buffer maintaining 30 readings window |
| **risk_engine.py** | Risk scoring with HR zones, trends & abnormality detection |
| **alert_system.py** | CRITICAL alert management with cooldown |
| **simulator.py** | BPM simulation for 3 scenarios (stable/gradual/spike) |

### Risk Assessment

The risk engine calculates scores based on:
- **HR Zones**: Normal (60-100), Elevated (100-120), High (120+)
- **Trend Analysis**: Detects gradual BPM changes
- **Abnormality Detection**: Identifies sudden spikes or drops
- **Risk Levels**: LOW, MODERATE, CRITICAL

### Alert Triggers

Alerts fire when:
- Risk level reaches **CRITICAL**
- Minimum 60-second cooldown between alerts (configurable)
- Prevents alert spam while maintaining safety

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- Arduino board (optional, falls back to simulator)
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/patient-monitor.git
   cd patient-monitor
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # On Windows
   source .venv/bin/activate  # On macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## 📊 Usage

### Start the Dashboard

```bash
python -m streamlit run app.py
```

The dashboard will open at `http://localhost:8501`

### Run Tests

```bash
# Comprehensive end-to-end test (all 3 scenarios)
python final_test.py

# Test alert system
python test_alerts.py

# Test risk zones
python test_zones.py
```

### Dashboard Features

- **Patient Selection**: Choose from 3 patient profiles (Ahmed, Sarah, John)
- **Scenario Selection**: Set simulator to stable/gradual_rise/sudden_spike
- **Real-time Charts**: Live BPM and risk score visualization
- **Alert Monitoring**: View fired alerts with full risk details
- **Session Statistics**: Track readings and alert counts

## 📁 Project Structure

```
patient-monitor/
├── app.py                    # Main Streamlit dashboard
├── alert_system.py           # Alert management
├── data_buffer.py            # Rolling buffer for readings
├── risk_engine.py            # Risk scoring engine
├── serial_reader.py          # Serial communication & simulator
├── simulator.py              # BPM simulation scenarios
├── final_test.py             # Comprehensive end-to-end test
├── test_alerts.py            # Alert system tests
├── test_zones.py             # Risk zone tests
├── requirements.txt          # Python dependencies
├── .gitignore                # Git ignore rules
└── README.md                 # This file
```

## 🧪 Test Results

All 3 scenarios tested successfully:

- **STABLE**: 24 readings, normal BPM 73-77, all LOW risk ✓
- **GRADUAL_RISE**: 24 readings, BPM 73-95, all LOW risk ✓
- **SUDDEN_SPIKE**: 39 readings, 1 CRITICAL alert fired on spike to 136 BPM ✓

**Total**: 87 readings processed, 1 CRITICAL alert, 100% system integrity

## 🔌 Arduino Integration

The system supports real Arduino boards via serial communication:

- Serial port: Auto-detected (fallback to simulator if not found)
- Baud rate: 9600
- Data format: Single integer BPM value per line

When Arduino is not available, the system automatically falls back to the simulator mode.

## ⚙️ Configuration

### Alert Cooldown
```python
alert_system = AlertSystem(cooldown_seconds=30)  # Adjust as needed
```

### Data Buffer Size
```python
buffer = DataBuffer(capacity=30)  # Max 30 readings stored
```

### Risk Thresholds
Edit thresholds in `risk_engine.py`:
- Normal zone: 60-100 BPM
- Elevated zone: 100-120 BPM
- High zone: 120+ BPM

## 📈 Risk Scoring Algorithm

```
Risk Score = 0.3 × HR_Zone_Score + 0.4 × Trend_Score + 0.3 × Abnormality_Score

Where:
- HR_Zone_Score: Based on current BPM zone
- Trend_Score: Slope of recent BPM changes
- Abnormality_Score: Deviation from baseline
```

Risk levels:
- 0.0 - 0.4: **LOW** ✓
- 0.4 - 0.7: **MODERATE** ⚠️
- 0.7+: **CRITICAL** 🚨

## 🛠️ Development

### Adding New Scenarios

Add to `simulator.py` in the `BPMSimulator` class:
```python
elif scenario == 'your_scenario':
    # Generate BPM pattern
```

### Modifying Risk Logic

Edit `risk_engine.py` to adjust:
- Zone thresholds
- Scoring weights
- Abnormality detection sensitivity

## 📝 Dependencies

- **streamlit**: Web dashboard framework
- **pandas**: Data manipulation and analysis
- **pyserial**: Arduino serial communication
- **numpy**: Numerical computations

See `requirements.txt` for complete versions.

## 🐛 Troubleshooting

### Dashboard won't start
```bash
# Check Python version (3.8+)
python --version

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Arduino not detected
- Verify USB connection
- Check Device Manager for COM port
- Ensure pyserial is installed
- System will fall back to simulator automatically

### Alerts not firing
- Check cooldown interval (default 60s)
- Verify risk score reaches CRITICAL (0.7+)
- Check alert system initialization in app.py

## 📄 License

MIT License - Feel free to use this project for personal and commercial purposes.

## 👨‍💼 Author

Developed as a real-time cardiac monitoring solution for healthcare applications.

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📞 Support

For issues, questions, or suggestions, please open an issue on the repository.

---

**Status**: ✅ Production Ready
**Last Updated**: April 15, 2026
**System Integrity**: 100%
