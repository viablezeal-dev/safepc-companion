"""Local, heuristic warning signs. No requests, persistence or safety verdicts."""
import re
from urllib.parse import urlsplit

RULES = (
    (r'\b(?:move|transfer|send|withdraw)\b.{0,70}\b(?:safe|secure|protect|safeguard|fraud)\b|\b(?:safe|secure) account\b',
     'Moving money for protection is a common scam. Stop and call the number on your bank card.'),
    (r"\b(?:grandma|grandpa|mom|dad|grandchild|grandson|granddaughter)\b.{0,120}\b(?:bail|jail|accident|emergency|money|new number)\b",
     'Someone may be pretending to be family. Call the person on a number you already know, even if the voice sounds familiar.'),
    (r"\b(?:don.t (?:tell|contact|call)|keep (?:this|it) (?:a secret|between us)|stay on the (?:line|phone))\b",
     'Pressure to stay on the line or keep secrets can isolate you. Stop and check with someone you trust.'),
    (r'\b(?:do not (?:shut down|turn off|restart)|computer (?:has been |is )?(?:blocked|locked)|windows defender security center)\b',
     'Fake warnings can look real. Do not call a number shown in a pop-up.'),
    (r'\b(?:read|send|tell|give|share|text)\b.{0,45}\b(?:code|pin)\b',
     'Do not give a caller a sign-in code or PIN. Open your usual app yourself to check your account.'),
    (r'\b(anydesk|teamviewer|ultraviewer|rustdesk|quick assist|remote access)\b', 'Remote access mentioned: do not give an unexpected caller control of your computer.'),
    (r'\b(gift cards?|bitcoin|crypto(?:currency)?|wire transfer)\b', 'Unusual payment method mentioned: verify the request independently.'),
    (r'\b(act now|immediately|urgent|within \d+ hours?|account (?:will be |has been )?(?:locked|suspended)|final warning)\b', 'Urgency or threats: scammers often pressure people into acting before checking.'),
    (r'\b(password|verification code|one.time (?:code|password)|social security number|\bOTP\b)\b', 'Sensitive information mentioned: never share passwords or one-time codes with unsolicited contacts.'),
    (r'\b(refund|overpayment|computer (?:is )?infected|security alert|technical support)\b', 'A common scam theme is mentioned. Verify through a contact you already trust.'),
)

def inspect_message(message: str) -> list[str]:
    normalized = " ".join(message.casefold().split())
    warnings = [note for pattern, note in RULES if re.search(pattern, normalized, re.I)]
    billing = re.search(r'\b(?:invoices?|subscription|(?:auto[ -]?)?renew(?:ed|al|ing|s)?|charged|payment received|order confirmation|receipt)\b', normalized)
    if billing and re.search(r'\b(?:call|dial|cancel|dispute|unauthori[sz]ed|did not|not you|refund|helpline|contact support)\b', normalized):
        warnings.insert(0, 'Unexpected bill or renewal? Do not call the number in it. Open your usual account app and check your bank statement directly.')
    if billing and re.search(r'\b(?:new|changed?|updated?|different|revised)\s+(?:payment|wire|bank|routing|account)\b', normalized):
        warnings.insert(0, 'Payment details may have changed. Call the supplier using a number you already had before paying.')
    if re.search(r'\b(?:qr[ -]?code|scan (?:this|the) code)\b', normalized):
        warnings.append('A QR code can hide a website. Use Check a QR code to inspect a screenshot without opening it.')
    for raw in re.findall(r'(?i)https?://[^\s<>"\']+', message):
        try:
            url = urlsplit(raw.rstrip('.,);!?'))
            host = url.hostname or ''
            if url.username is not None or url.password is not None:
                warnings.append('A link contains user information before its host, which can disguise its destination.')
            if host.startswith('xn--') or '.xn--' in host or any(ord(c) > 127 for c in host):
                warnings.append('A link uses an internationalized domain name. Check its spelling carefully.')
            if url.scheme.lower() == 'http':
                warnings.append('A link uses unencrypted HTTP. Do not enter sensitive information.')
            if host.lower() in {'bit.ly', 'tinyurl.com', 't.co', 'is.gd', 'ow.ly'}:
                warnings.append('A shortened link hides its destination.')
            if re.fullmatch(r'\d{1,3}(?:\.\d{1,3}){3}', host) or ':' in host:
                warnings.append('A link uses a numerical IP address rather than a familiar domain name.')
        except ValueError:
            warnings.append('A link could not be interpreted. Verify it independently.')
    return list(dict.fromkeys(warnings))

