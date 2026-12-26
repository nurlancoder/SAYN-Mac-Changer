# SAYN MAC Changer

A command-line tool for Linux that changes the MAC address of a network interface. It can generate random or vendor-style addresses, rotate them on a schedule and restore the original.

## Features

- Random, vendor-style or fully custom MAC addresses
- Vendor prefixes: Apple, Samsung, Dell, HP, Cisco, Intel, Microsoft, Google
- Automatic rotation at a set interval
- Backs up the original address before the first change, and can restore it
- Tries several system tools in turn, including `macchanger` if it is installed
- Detects a suitable interface when none is given
- Checks connectivity after a change
- Interactive menu when started without options
- Keeps the last 100 changes in a JSON log

## Requirements

- Linux with root privileges
- Python 3.6+ (standard library only)
- `iproute2` or `net-tools`
- `macchanger` (optional)

## Getting started

```bash
git clone https://github.com/nurlancoder/SAYN-Mac-Changer.git
cd SAYN-Mac-Changer
sudo python3 mac_changer.py
```

## Options

| Option | Description | Example |
|---|---|---|
| `-I`, `--interface` | Interface to change | `eth0` |
| `-M`, `--mac` | Exact address, `r` for random, or a vendor name | `00:11:22:33:44:55`, `r`, `apple` |
| `-T`, `--time` | Rotation interval | `10s`, `30m`, `1h` |
| `-R`, `--restore` | Restore the original address | |
| `-L`, `--list` | List interfaces | |
| `-S`, `--status` | Show current status and recent changes | |
| `-V`, `--verbose` | Verbose output | |

## Examples

```bash
# Random address, changed every 10 seconds
sudo python3 mac_changer.py -I eth0 -M r -T 10s

# Address with an Apple prefix
sudo python3 mac_changer.py -I wlan0 -M apple

# Restore the original address
sudo python3 mac_changer.py -R
```

## Files

The original addresses are stored in `~/.sayn_mac_config.json` and the change log in `~/.sayn_mac_log.json`, in the home directory of the user running the script (root when using `sudo`, depending on its configuration).

## Troubleshooting

| Message | What to do |
|---|---|
| Interface not found | Check the name with `ip a` |
| Permission denied | Run the script with `sudo` |
| `ifconfig: command not found` | `sudo apt install net-tools` |

## Responsible use

Use this tool only on devices you own and on networks where changing your MAC address is allowed.

## Author

Nurlan Məmmədli: [GitHub](https://github.com/nurlancoder) · [LinkedIn](https://www.linkedin.com/in/nurlan-mammadli-b6a55b308/) · nurlanmammadli2@gmail.com

## License

MIT. See [LICENSE](LICENSE).
