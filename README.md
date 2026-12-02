# SafePC Companion

**Computer safety, in plain English.**

Windows-first · v0.2.0 development preview · Work in progress

SafePC Companion is a privacy-first desktop assistant for everyday computer users, especially people who are less comfortable with technology. It helps explain basic computer protections, recognize common scam warning signs and find practical next steps without overwhelming users with technical jargon.

## Current features

- **Home dashboard:** readable individual protection statuses, a last-checked timestamp and larger-text option.
- **Computer check:** read-only Microsoft Defender real-time protection and Windows Firewall profile checks. Missing or inconclusive data is reported as unknown.
- **Message and website checks:** local heuristic analysis of pasted text and HTTP(S) links. No links are visited.
- **Guided help:** plain-language advice for unexpected phone calls, remote access, finding trusted help and responding to suspected scams.
- **Privacy-first design:** no account, API key, external Python dependency or automatic changes to system settings.

## Run from source

Install Python 3.10 or newer with Tkinter (included in the standard Windows installer), download or clone this repository, and open a terminal in the project folder.

```powershell
py app.py
```

Alternatively, run `python app.py`. Windows security checks can be unavailable on restricted accounts. Other operating systems can use the message checker and guidance, but Windows security checks report unknown.

## Development and testing

```powershell
py -m unittest discover -s tests -v
```

The tests cover warning-sign rules, interpretation of Windows security status and dashboard status classification. The v0.1 prototype was manually tested on one Windows computer. The v0.2 interface is awaiting a new Windows validation pass.

See [manual test record](docs/testing.md) and [changelog](CHANGELOG.md).

## Privacy and limitations

The application makes no network requests, does not open submitted links, and does not save pasted messages or check results. The operating system may retain clipboard history. Remove sensitive details before pasting.

This is not antivirus, a malware scan, a URL reputation service or a guarantee of computer safety. Legitimate messages can trigger warning signs, and scams can evade detection. The computer check covers two specific built-in Windows protections, not every installed security product. Remote access and trusted-help pages currently provide education only; they do not detect software, monitor sessions or store contacts.

## Public development roadmap

| Version | Planned focus | Status |
| --- | --- | --- |
| 0.1 | Proof of concept: local scam analysis and security checks | Initial Windows tests completed |
| 0.2 | Dashboard, accessible navigation, provisional branding and guidance | Implemented; testing pending |
| 0.3 | Additional computer checks, Windows Update and remote access software inventory | Planned |
| 0.4 | Expanded scam rules and guided assistance | Planned |
| 0.5 | Trusted contacts and security education | Planned |
| 0.9 | Windows executable, installer and wider beta testing | Planned |
| 1.0 | First stable public release | Planned |

Accessibility, security review and testing with different Windows configurations remain ongoing priorities. The roadmap is provisional.

## Project status and licensing

This is a personal development project, not a production security product. The name and branding are provisional. Licensing is not yet finalized; publication of the source is not a grant of an open-source license. All rights reserved, subject to applicable law and platform terms.

Developed by viablezeal-dev.
