# SafePC Companion

**Computer safety, in plain English.** • 0.6.0 development preview

Get help deciding what to do about a suspicious call, message or pop-up. No account or web service is required. SafePC is not antivirus, a malware scanner or a guarantee of safety.

## Try the preview

If you have a packaged preview, extract it completely first. On Windows x64, open SafePC Companion.exe with the runtime folder next to it. On a Mac, extract the matching arm64 (Apple silicon) or x86_64 (Intel) app ZIP from the Actions artifact, then open SafePC Companion.app. Preview builds are not signed by a verified publisher or notarized. Do not override security warnings. Use fictional data and only your own test images.

For the source version, download the source ZIP and extract it. You need Python 3.10 or later with Tkinter. Open a terminal in the extracted folder.

- Windows: run `py app.py` (or `python app.py`).
- macOS: try `python3 -m tkinter` to check Tk, close the test window and run `python3 app.py`. Mac support is experimental and has not been verified on hardware.

No third-party packages are required to run from source.

**Testing for the first time?** Try the [10-minute family feedback guide](docs/family-feedback.md) with invented information.

## What you can do

- The home screen has six large choices. Use Computer & remote access for system checks or the red help button for urgent steps.
- Check a QR code from your own cropped PNG. Use a single, square, dark-on-white code with a blank border, up to 4 million pixels. Versions 1 to 6 only. Quarter turns are supported. Photos, skew, damaged symbols and some encodings will fail. The reader checks parity and rejects damage rather than attempting repair. It shows a website host without opening the address. Other payloads are withheld. No reputation lookup or malware detection.
- Look for renewal notices asking you to call and supplier invoices with changed payment details. Verify through the official app or a number you knew before the message.
- Choose what a caller is asking you to do and get a plain-language next step.
- Check a pasted message or HTTP(S) link. The local rules can miss scams and flag legitimate messages. They do not open links or authenticate senders. A clean result cannot establish safety.
- Set up a trusted person. Use a phone number you already know. Review a short, prewritten request, then choose whether to copy it or open a draft in a configured email app. The app never sends it.
- Choose **Screen help** to review a PNG you created yourself. Windows users can also drag a rectangle on the main screen to capture that area. On Mac use Shift + Command + 4, then select your saved PNG. No live Mac capture or Windows checks on Mac.
- Drag over private details to replace those pixels with black. Check all edges using the scroll bars. Save a new PNG only after verifying the result. Discard to start over. Attach a reviewed copy manually if needed.
- On Mac, check FileVault and the application firewall. Unrecognized, transitional or unavailable results show as unknown. No administrator password is requested.
- On Windows or Mac, choose a separate read-only check for familiar remote support process names. Results are not a list of installed software or proof of active control. Renamed tools, browser sessions and other apps may be missed. Process lists are not stored.
- Windows only: check Microsoft Defender real-time protection and Windows Firewall profiles. Missing or inconclusive status is unknown. These read-only checks do not detect remote sessions or cover every security product.

## Privacy and limits

SafePC does not save your pasted text or check results to disk. Clipboard history can retain copied data. No screenshots or pasted content go into help requests. Opening a draft shares the recipient, subject and short message with your mail handler, which may sync or retain drafts. Verify the address before sending.

An optional contact is stored unencrypted in `%LOCALAPPDATA%/SafePCCompanion/contact.json` on Windows or `~/SafePCCompanion/contact.json` on Mac. Anyone with access to that profile could read or change it. Use Edit contact → Forget contact to delete it. Removing the application folder alone does not delete it.

Screen contents may change between selection and capture. No automatic sensitive-data detection is performed. Review the whole image before saving. Existing originals remain unredacted and may sync to cloud storage. Use only screenshots you created. PNG input is limited to 16 million pixels, 12,000 pixels per dimension and 32 MB. Large displays, mixed scaling and multiple monitors need more testing.

## Development

Run `python -B -m unittest discover -s tests -v` from a graphical session. Use `python3` on Mac. Tests use synthetic data and mocked email handlers. A native build can be attempted on each target OS in a fresh virtual environment with `python -m pip install pyinstaller` followed by `python build_preview.py`. Output goes in dist. Mac packaging launches an app self-test before creating a ZIP. The hosted Mac workflow builds on Intel and Apple silicon with a 14-day artifact retention period. On Windows, python build_windows.py is an alternate offline portable build requiring a clean 64-bit Python 3.10 installation with Tk and the .NET Framework compiler. The bundled runtime is not automatically updated. Use a current patched runtime for production. Signing, notarization, independent testing and installer testing are pending.

See [changelog](CHANGELOG.md) and [earlier manual test notes](docs/testing.md). Future work includes expanded Windows checks, remote support software education, accessibility testing and distribution.

## Guidance references

- [FTC: Family emergency impersonation](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes)
- [FTC: Tech support calls](https://consumer.ftc.gov/consumer-alerts/2020/04/hang-tech-support-calls)
- [FTC: Bank impersonation](https://consumer.ftc.gov/consumer-alerts/2024/06/got-call-about-fraud-activity-your-bank-account-it-could-be-scammer)

## Project status and licensing

This is a personal development project, not a production security product. The name and branding are provisional. Licensing is not yet finalized; publication of the source is not a grant of an open-source license. All rights reserved, subject to applicable law and platform terms.

Developed by viablezeal-dev.
