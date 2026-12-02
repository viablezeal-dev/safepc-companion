# safepc-companion
A privacy-first computer safety companion designed to help everyday users recognize scams and understand their computer's security.

SafePC Companion
Early development preview · Windows-first · Work in progress

A straightforward computer safety assistant for people who are not comfortable with technology. The goal is to help users recognize common scam warning signs, understand basic computer protections, and know what to do when something does not feel right.
Current prototype
- Read-only checks of Microsoft Defender real-time protection and Windows Firewall profiles. Unavailable results are reported as unknown.
- Local warning-sign analysis of pasted messages and HTTP(S) links. No links are visited, and no verdict of safety is given.
- Plain-language guidance for suspected scams and unexpected remote access.
- Desktop interface with larger text and keyboard-accessible controls.
Run from source
On Windows, install Python 3.10 or newer with Tkinter (included in the standard Windows Python installer). Download the source, open a terminal in its folder, and run:
python app.py
No third-party Python packages, API keys or administrator elevation are requested. Some Windows checks may be unavailable under restricted accounts. The message checker also works on other platforms with Python and Tkinter; Windows checks will show unknown.
Tests
python -m unittest discover -s tests -v
The tests cover warning-sign rules and security-status interpretation. Live Windows checks and desktop usability still need testing on real Windows systems.
Privacy and limitations
The prototype makes no network requests and does not save pasted messages or computer check results. Clipboard contents may still be retained by the operating system. Remove sensitive information before pasting. It does not replace antivirus, professional technical support or independent verification. Legitimate messages can trigger warnings and scams can evade detection. It checks specific built-in protections, not overall device safety. No automatic remediation is performed.
Public roadmap
- [x] Initial desktop interface
- [x] Local message warning-sign checks
- [x] Basic read-only Windows protection checks
- [x] Emergency scam guidance
- [ ] Test on Windows 10/11 with different security configurations
- [ ] Accessibility and usability testing with non-technical users
- [ ] Improve detection rules and reduce false positives
- [ ] Evaluate safe Windows update reporting and trusted-contact features
- [ ] Evaluate a signed Windows installer
Project status and licensing
This is a personal development project, not a production security product. The name is provisional. Licensing is not yet finalized; publication of the source is not a grant of an open-source license. All rights reserved, subject to applicable law and platform terms.

Developed by viablezeal-dev.
