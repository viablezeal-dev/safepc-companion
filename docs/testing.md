# Manual testing record

## 2026-12-02 — v0.1 development preview

Evidence: screenshots supplied by the maintainer from one Windows computer. Exact Windows build and Python version were not recorded. These are observations of application output, not independent verification of the operating system's security state.

| Scenario | Observed result | Status |
| --- | --- | --- |
| Launch desktop application | Window opened | Pass |
| Microsoft Defender check | Enabled | Pass |
| Firewall check | Enabled for all three profiles | Pass |
| Fictional tech-support scam | Five expected warning categories displayed | Pass |
| Disguised URL using user info | Disguised destination warning | Pass |
| Shortened URL | Hidden destination warning | Pass |
| Ordinary dinner invitation | No matching warning signs found | Pass |
| HTTP URL | Unencrypted connection warning | Pass |
| Emergency guidance screen | Not yet confirmed | Pending |

No suspicious links were intentionally opened. The sample outcomes do not establish detection accuracy across real scams.

## v0.2 — retest checklist

- [ ] Launch and verify the dashboard layout at normal and larger text sizes.
- [ ] Navigate all six actions and return Home.
- [ ] Run the computer check and verify the status labels and timestamp.
- [ ] Repeat the five message/link scenarios above.
- [ ] Check that Clear removes the input and result.
- [ ] Read emergency, phone, remote access and trusted-help guidance.
- [ ] Check keyboard navigation, focus visibility, scrolling and window resizing.
- [ ] Test on other supported Windows configurations, including limited permissions.
- [ ] Run the automated tests.

Do not disable security protections on a real computer to test a warning state; use mocked data in unit tests instead.
