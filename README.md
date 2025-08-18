# 🔀 SAYN MAC Changer 

![Python](https://img.shields.io/badge/python-3.6+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Linux-lightgrey.svg)

<p align="center">
  <img src="https://github.com/nurlancoder/SAYN-Mac-Changer/blob/main/assets/sayn-banner.png?raw=true" alt="SAYN MAC Changer Banner">
</p>

A professional MAC address changing utility with scheduled rotation capabilities, designed for security professionals and privacy-conscious users.

## ✨ Features

- 🎲 **Random MAC generation** - Generate valid random MAC addresses instantly
- ⏱️ **Scheduled rotation** - Automatically change MAC at specified intervals
- 🔍 **Input validation** - Comprehensive validation for all parameters
- 📊 **Status feedback** - Clear success/failure notifications
- 🛡️ **Network anonymity** - Enhance your privacy and bypass restrictions

## 📦 Installation

```bash
# Clone the repository
git clone https://github.com/nurlancoder/SAYN-Mac-Changer.git

# Navigate to project directory
cd SAYN-Mac-Changer

# Make the script executable
chmod +x sayn_mac_changer.py

🚀 Usage
sudo python3 sayn_mac_changer.py [options]

🔧 Options
Option	Description	Example
-I or --interface	Network interface to modify	eth0, wlan0
-M or --mac	MAC address (or 'r' for random)	00:11:22:33:44:55 or r
-T or --time	Change interval (h/m/s)	30m, 1h, 10s
📋 Examples
Basic Usage
bash
# Change to random MAC once
sudo python3 sayn_mac_changer.py -I wlan0 -M r
Scheduled Rotation
bash
# Change MAC every 15 minutes
sudo python3 sayn_mac_changer.py -I eth0 -M r -T 15m
Specific MAC Address
bash
# Set specific MAC address
sudo python3 sayn_mac_changer.py -I wlan0 -M 00:11:22:33:44:55
📌 Requirements
🐧 Linux operating system

🐍 Python 3.6+

🔒 Root privileges

ifconfig utility

🧩 Project Structure
text
SAYN-Mac-Changer/
├── assets/                  # Graphics and icons
├── sayn_mac_changer.py      # Main script
├── README.md                # This documentation
└── LICENSE                  # MIT License file
🤝 Contributing
Contributions are welcome! Please follow these steps:

Fork the project

Create your feature branch (git checkout -b feature/AmazingFeature)

Commit your changes (git commit -m 'Add some amazing feature')

Push to the branch (git push origin feature/AmazingFeature)

Open a Pull Request

📜 License
Distributed under the MIT License. See LICENSE for more information.

📬 Contact
Nurlan Mammadli
✉️ nurlanmammadli2@gmail.com
🔗 LinkedIn Profile
🐱 GitHub Profile
