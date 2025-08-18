# 🔀 SAYN MAC Changer 

![Python](https://img.shields.io/badge/python-3.6+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Linux-lightgrey.svg)
![Maintenance](https://img.shields.io/badge/Maintained%3F-Yes-brightgreen.svg)

Peşəkar MAC ünvanı dəyişdirici (changer) — təhlükəsizlik mütəxəssisləri və məxfilik həvəskarları üçün hazırlanmışdır. Avtomatik rotasiya, vendor spoofing, backup/restore və logging funksiyaları ilə təchiz olunmuşdur.

✨ Xüsusiyyətlər
🎲 Random MAC generation – Təsadüfi və etibarlı MAC ünvanları yaradır
🏭 Vendor Spoofing – Apple, Samsung, Dell, HP, Cisco, Intel, Microsoft, Google kimi vendorlara aid MAC ünvanı təqlid edir
📝 Backup & Restore – Orijinal MAC ünvanınızı yadda saxlayır və bərpa edə bilir
🔄 Scheduled rotation – Müəyyən intervalla (10s, 5m, 1h və s.) avtomatik MAC dəyişmə
📊 Logging – Bütün dəyişiklikləri .json log faylında saxlayır (son 100 əməliyyat)
🕵️ Auto-detection – Ən uyğun şəbəkə interfeysini avtomatik seçir
🎛️ Interactive Mode – İstifadəçi dostu seçim menyusu ilə işləyə bilir
📡 Connectivity Test – MAC dəyişikliyindən sonra şəbəkə bağlantısını yoxlayır
📋 Status Monitor – İnterfeysin mövcud və orijinal MAC ünvanlarını, logları göstərir
⚡ Fail-Safe – Bütün metodlar (ifconfig, ip, macchanger) sınaqdan keçirilir


📦 Installation
Clone the repository
git clone https://github.com/nurlancoder/SAYN-Mac-Changer.git

Go to the project folder
cd SAYN-Mac-Changer

Make the script executable
chmod +x mac_changer.py

🚀 Usage
Basic command structure:
sudo python3 mac_changer.py [options]

🔧 Parameters
Option	Description	Example
-I / --interface	Interface whose MAC address will be changed	eth0, wlan0
-M / --mac	MAC address (or r for random, vendor name)	00:11:22:33:44:55, r, apple
-T / --time	Change intervals (h/m/s)	10s, 30m, 1h
-R / --restore	Restores the original MAC address	-
-L / --list	Shows available interfaces	-
-S / --status	Displays current status and logs	-
-V / --verbose	Enables verbose output (logging)	-
📋 Usage Examples

🔄 Periodic change (every 10 seconds)
sudo python3 mac_changer.py -I eth0 -M r -T 10s

🏭 Vendor MAC spoofing (Apple)
sudo python3 mac_changer.py -I wlan0 -M apple

♻ Restore original MAC
sudo python3 mac_changer.py -R

📡 Show status
sudo python3 mac_changer.py -S

🎛️ Interactive mode
sudo python3 mac_changer.py

📌 Requirements
🐧 Linux OS (Kali, Ubuntu, etc.)
🐍 Python 3.6+
🔒 Root privileges (sudo)
ifconfig and ip utilities (net-tools, iproute2)
(Optional) macchanger tool

🧩 Project Structure
SAYN-Mac-Changer/
├── mac_changer.py           # Main script
├── README.md                # Documentation
├── LICENSE                  # MIT License
└── assets/                  # Graphics and icons

🛠️ Troubleshooting
❌ "Interface not found"
Check the interface name with ifconfig or ip a

❌ "Permission denied"
Run the script with sudo:
sudo python3 mac_changer.py ...


❌ "ifconfig: command not found"
Install net-tools package:

sudo apt install net-tools

🤝 Contributing
Fork the repo
Create a new branch (git checkout -b feature/awesome-feature)
Commit your changes (git commit -m 'Added awesome feature')
Push the branch (git push origin feature/awesome-feature)
Open a Pull Request

📜 License
Distributed under the MIT License. See LICENSE for more information.

📬 Contact
👨‍💻 Nurlan Məmmədli
📧 nurlanmammadli2@gmail.com
🔗 LinkedIn
🐱 GitHub

<div align="center"> <sub>❤ SAYN MAC Changer — A powerful tool for privacy and security</sub> </div>
