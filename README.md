# SafePC Companion

**Computer safety, in plain English.** • 0.5.0 development preview

Get help deciding what to do about a suspicious call, message or pop-up. No account or web service is required. SafePC is not antivirus, a malware scanner or a guarantee of safety.

## Try the preview

Download the source ZIP and extract it. You need Python 3.10 or later with Tkinter. Open a terminal in the extracted folder.

- Windows: run `py app.py` (or `python app.py`).
- macOS: try `python3 -m tkinter` to check Tk, close the test window and run `python3 app.py`. Mac support is experimental and has not been verified on hardware.

No third-party packages are required to run from source. There is no signed installer yet. Do not bypass operating system security warnings.

**Testing for the first time?** Try the [10-minute family feedback guide](docs/family-feedback.md) with invented information.

## What you can do

- Choose what a caller is asking you to do and get a plain-language next step.
- Check a pasted message or HTTP(S) link. The local rules can miss scams and flag legitimate messages. They do not open links or authenticate senders. A clean result cannot establish safety.
- Set up a trusted person. Use a phone number you already know. Review a short, prewritten request, then choose whether to copy it or open a draft in a configured email app. The app never sends it.
- Choose **Screen help** to review a PNG you created yourself. Windows users can also drag a rectangle on the main screen to capture that area. On Mac use Shift + Command + 4, then select your saved PNG. No live Mac capture or Windows checks on Mac.
- Drag over private details to replace those pixels with black. Check all edges using the scroll bars. Save a new PNG only after verifying the result. Discard to start over. Attach a reviewed copy manually if needed.
- Windows only: check Microsoft Defender real-time protection and Windows Firewall profiles. Missing or inconclusive status is unknown. These read-only checks do not detect remote sessions or cover every security product.

## Privacy and limits

SafePC does not save your pasted text or check results to disk. Clipboard history can retain copied data. No screenshots or pasted content go into help requests. Opening a draft shares the recipient, subject and short message with your mail handler, which may sync or retain drafts. Verify the address before sending.

An optional contact is stored unencrypted in `%LOCALAPPDATA%/SafePCCompanion/contact.json` on Windows or `~/SafePCCompanion/contact.json` on Mac. Anyone with access to that profile could read or change it. Use Edit contact → Forget contact to delete it. Removing the application folder alone does not delete it.

Screen contents may change between selection and capture. No automatic sensitive-data detection is performed. Review the whole image before saving. Existing originals remain unredacted and may sync to cloud storage. Use only screenshots you created. PNG input is limited to 16 million pixels, 12,000 pixels per dimension and 32 MB. Large displays, mixed scaling and multiple monitors need more testing.

## Development

Run `python -B -m unittest discover -s tests -v` from a graphical session. Use `python3` on Mac. Tests use synthetic data and mocked email handlers. A native build can be attempted on each target OS in a fresh virtual environment with `python -m pip install pyinstaller` followed by `python build_preview.py`. Output goes in dist. Packaging, signing, notarization and installer testing are pending.

See [changelog](CHANGELOG.md) and [earlier manual test notes](docs/testing.md). Future work includes expanded Windows checks, remote support software education, accessibility testing and distribution.

## Guidance references

- [FTC: Family emergency impersonation](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes)
- [FTC: Tech support calls](https://consumer.ftc.gov/consumer-alerts/2020/04/hang-tech-support-calls)
- [FTC: Bank impersonation](https://consumer.ftc.gov/consumer-alerts/2024/06/got-call-about-fraud-activity-your-bank-account-it-could-be-scammer)

## Project status and licensing

This is a personal development project, not a production security product. The name and branding are provisional. Licensing is not yet finalized; publication of the source is not a grant of an open-source license. All rights reserved, subject to applicable law and platform terms.

Developed by viablezeal-dev.
