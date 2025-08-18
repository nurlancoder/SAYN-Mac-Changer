# 🔀 SAYN MAC Changer 

![Python](https://img.shields.io/badge/python-3.6+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Linux-lightgrey.svg)
![Maintenance](https://img.shields.io/badge/Maintained%3F-Yes-brightgreen.svg)

A professional MAC address changing utility with scheduled rotation capabilities, designed for security professionals and privacy-conscious users.

## ✨ Features

- 🎲 **Random MAC generation** - Generate valid random MAC addresses instantly
- ⏱️ **Scheduled rotation** - Automatically change MAC at specified intervals
- 🔍 **Comprehensive validation** - Strict validation for all inputs (MAC format, interface, time)
- 📊 **Visual feedback** - Color-coded status messages (success/warning/error)
- 🛡️ **Network anonymity** - Enhance your privacy and bypass restrictions
- 🔄 **Auto-recovery** - Attempts to restore network connection after changes
- 📝 **Activity logging** - Verbose output of all operations

## 📦 Installation

```bash
# Clone the repository
git clone https://github.com/nurlancoder/SAYN-Mac-Changer.git

# Navigate to project directory
cd SAYN-Mac-Changer

# Install requirements (if any)
sudo pip install -r requirements.txt  # Only if you add dependencies later

# Make the script executable
chmod +x mac_changer.py

🚀 Usage
Basic command structure:

bash
sudo python3 mac_changer.py [options]
🔧 Options
Option	Description	Example
-I or --interface	Network interface to modify	eth0, wlan0
-M or --mac	MAC address (or 'r' for random)	00:11:22:33:44:55 or r
-T or --time	Change interval (h/m/s)	30m, 1h, 10s
📋 Examples
Basic Usage
bash
# Change to random MAC once
sudo python3 mac_changer.py -I wlan0 -M r
Scheduled Rotation
bash
# Change MAC every 15 minutes
sudo python3 mac_changer.py -I eth0 -M r -T 15m
Specific MAC Address
bash
# Set specific MAC address
sudo python3 mac_changer.py -I wlan0 -M 00:11:22:33:44:55
Interactive Mode
bash
# Run without arguments for interactive prompts
sudo python3 mac_changer.py
📌 Requirements
🐧 Linux operating system (Kali, Ubuntu, etc.)

🐍 Python 3.6+

🔒 Root privileges (sudo)

ifconfig utility (usually pre-installed)

net-tools package (if ifconfig is missing)

🧩 Project Structure
text
SAYN-Mac-Changer/
├── assets/                  # Graphics and icons
├── mac_changer.py           # Main script
├── README.md                # Documentation
├── LICENSE                  # MIT License
└── requirements.txt         # Python dependencies (if added later)
🛠️ Troubleshooting
Error: "Interface not found"

Verify interface name with ifconfig or ip a

Check for typos in interface name

Error: "Permission denied"

Ensure you're running with sudo

sudo python3 mac_changer.py [options]

Error: "ifconfig: command not found"

Install net-tools: sudo apt install net-tools

🤝 Contributing
We welcome contributions! Please follow these steps:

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

<div align="center"> <sub>Built with ❤︎ by Nurlan Mammadli and contributors</sub> </div> ```
Key improvements made:
