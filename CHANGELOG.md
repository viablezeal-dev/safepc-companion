# Changelog

## 0.2.0 — 2026-12-02 (development preview)

- Replaced the original tabs with a dashboard, six task-oriented actions and persistent Home and emergency navigation.
- Added individual security status indicators, a last-checked timestamp, and a larger-text option.
- Added distinct message and link entry points using the existing local checker.
- Added plain-language guidance for unexpected calls, remote access and finding trusted help.
- Kept the existing security checks and warning-sign rules unchanged.
- Added a regression test for the dashboard's interpretation of known and unknown results.

**Validation:** New interface awaiting Windows testing. No new security detection capabilities are claimed.

## 0.1.0 — 2026-12-02 (proof of concept)

- Initial Tkinter desktop application.
- Read-only Microsoft Defender and firewall checks.
- Local heuristic scam message and URL analysis.
- Emergency scam guidance.
- Initial automated test suite.
- First successful manual Windows checks and five message/link scenarios on the maintainer's computer. See [testing notes](docs/testing.md).
