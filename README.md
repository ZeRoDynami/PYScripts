# Python Learning Scripts

Small Python experiments for desktop automation, text/PDF/image utilities, and
basic network monitoring. These are learning examples—not production
security, scraping, or data-processing tools.

## Projects

| File | Purpose | Important limits |
| --- | --- | --- |
| [`adskipper.py`](adskipper.py) | Local screen-template matching for clicking a visible skip control | Requires desktop capture/click permissions; templates may not match current UI |
| [`ddos.py`](ddos.py) | Local TCP connection-rate demonstration | Not a DDoS detector or mitigation system; defaults to loopback |
| [`firewall.py`](firewall.py) | TCP client-IP allowlist demonstration | Application-layer demo only; does not configure a host or cloud firewall |
| [`mi.py`](mi.py) | Interactive collection of proofreading, PDF, image, audio, and URL utilities | Optional third-party packages and online services are required |

## Python setup

Use Python 3.10 or newer in a virtual environment. `requirements.txt` pins the
current dependencies for the screen automation example. Install it in an
isolated environment, not into a system Python, and review the permissions
requested by your operating system:

```bash
python -m venv .venv
# Activate .venv for your shell, then:
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

`mi.py` uses optional packages depending on the selected menu action, including
`lmproof`, `tabula-py`, `Pillow`, `pytube`, `pygame`, `gTTS`, `img2pdf`, and an
FPDF-compatible package. Java may also be needed by `tabula-py`. Install only
the packages for features you intend to use, from trusted package sources,
after reviewing their current compatibility and security advisories.

## Run

```bash
python adskipper.py --help
python ddos.py --help
python firewall.py --help
python mi.py
```

The TCP demonstrations bind to `127.0.0.1` by default. Keep them local unless
you understand and intentionally configure the network exposure. The monitor
only counts accepted connections in a time window; real DDoS defense requires
upstream capacity, network telemetry, and provider or network-layer
mitigations. The allowlist demo filters client IPs in one application and is
not a substitute for Windows Firewall, `nftables`, cloud security groups, or
another operating-system/network control.

## Privacy and acceptable use

- `adskipper.py` captures the local screen and can click. Keep PyAutoGUI's
  fail-safe enabled and stop it by moving the pointer to the upper-left corner.
- URL shortening sends the supplied URL to TinyURL; do not submit private or
  sensitive URLs.
- Text-to-speech and video utilities contact external services. Use them only
  with content you are authorized to process and consistent with the service's
  terms.
- The similarity checker is a simple text heuristic, not a plagiarism
  determination.
