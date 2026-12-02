"""Local, heuristic warning signs. No requests, persistence or safety verdicts."""
import re
from urllib.parse import urlsplit

RULES = (
    (r'\b(anydesk|teamviewer|ultraviewer|rustdesk|quick assist|remote access)\b', 'Remote access mentioned: do not give an unexpected caller control of your computer.'),
    (r'\b(gift cards?|bitcoin|crypto(?:currency)?|wire transfer)\b', 'Unusual payment method mentioned: verify the request independently.'),
    (r'\b(act now|immediately|urgent|within \d+ hours?|account (?:will be |has been )?(?:locked|suspended)|final warning)\b', 'Urgency or threats: scammers often pressure people into acting before checking.'),
    (r'\b(password|verification code|one.time (?:code|password)|social security number|\bOTP\b)\b', 'Sensitive information mentioned: never share passwords or one-time codes with unsolicited contacts.'),
    (r'\b(refund|overpayment|computer (?:is )?infected|security alert|technical support)\b', 'A common scam theme is mentioned. Verify through a contact you already trust.'),
)

def inspect_message(message: str) -> list[str]:
    warnings = [note for pattern, note in RULES if re.search(pattern, message, re.I)]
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
