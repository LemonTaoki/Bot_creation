import zipfile
import os
import re
import hashlib

# ─────────────────────────────────────────────
# Known malware signatures (SHA256 hashes)
# ─────────────────────────────────────────────
KNOWN_MALWARE_HASHES = {
    "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855": "Empty/Null File",
    # Yahan aur hashes add kar sakte ho
}

# ─────────────────────────────────────────────
# Dangerous Android permissions
# ─────────────────────────────────────────────
DANGEROUS_PERMISSIONS = {
    "READ_SMS": "📩 SMS padh sakta hai",
    "SEND_SMS": "📤 SMS bhej sakta hai",
    "RECEIVE_SMS": "📨 SMS intercept kar sakta hai",
    "READ_CONTACTS": "👥 Contacts access karta hai",
    "RECORD_AUDIO": "🎙️ Mic se recording kar sakta hai",
    "ACCESS_FINE_LOCATION": "📍 Exact location track karta hai",
    "READ_CALL_LOG": "📞 Call history padh sakta hai",
    "PROCESS_OUTGOING_CALLS": "📵 Calls intercept kar sakta hai",
    "CAMERA": "📷 Camera access karta hai",
    "READ_EXTERNAL_STORAGE": "💾 Storage padh sakta hai",
    "WRITE_EXTERNAL_STORAGE": "💾 Storage mein likh sakta hai",
    "BIND_ACCESSIBILITY_SERVICE": "♿ Accessibility abuse (spyware risk)",
    "BIND_DEVICE_ADMIN": "🔑 Device admin rights maangta hai",
    "INSTALL_PACKAGES": "📦 Apps install kar sakta hai",
    "DELETE_PACKAGES": "🗑️ Apps delete kar sakta hai",
    "GET_ACCOUNTS": "🔐 Account credentials access",
    "USE_BIOMETRIC": "👆 Fingerprint/Face data access",
    "RECEIVE_BOOT_COMPLETED": "🔄 Boot pe auto-start hota hai",
}

# ─────────────────────────────────────────────
# Suspicious code patterns (regex)
# ─────────────────────────────────────────────
SUSPICIOUS_PATTERNS = [
    (rb"Runtime\.exec\(", "Runtime code execution"),
    (rb"ClassLoader", "Dynamic class loading"),
    (rb"DexClassLoader", "DEX dynamic loading (obfuscation risk)"),
    (rb"getDeviceId|getTelephonyManager", "Device ID harvesting"),
    (rb"sendTextMessage", "Hidden SMS sending"),
    (rb"HttpsURLConnection|OkHttp", "Network communication"),
    (rb"base64_decode|Base64\.decode", "Base64 encoded payload"),
    (rb"AES|DES|RSA|Cipher", "Encryption (possible data hiding)"),
    (rb"root|su\x00|superuser", "Root access attempt"),
    (rb"bitcoin|wallet|crypto|monero", "Crypto/Ransomware indicator"),
    (rb"keylog|keystroke", "Keylogger indicator"),
    (rb"overlay|draw over", "Screen overlay attack"),
]


def get_file_hash(filepath):
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def extract_permissions(apk_path):
    """AndroidManifest.xml se permissions nikalo"""
    found_permissions = []
    try:
        with zipfile.ZipFile(apk_path, 'r') as z:
            if 'AndroidManifest.xml' in z.namelist():
                manifest = z.read('AndroidManifest.xml')
                for perm in DANGEROUS_PERMISSIONS:
                    if perm.encode() in manifest:
                        found_permissions.append(perm)
    except Exception:
        pass
    return found_permissions


def scan_dex_files(apk_path):
    """DEX files mein suspicious patterns dhundo"""
    findings = []
    try:
        with zipfile.ZipFile(apk_path, 'r') as z:
            dex_files = [f for f in z.namelist() if f.endswith('.dex')]
            for dex in dex_files:
                content = z.read(dex)
                for pattern, description in SUSPICIOUS_PATTERNS:
                    if re.search(pattern, content, re.IGNORECASE):
                        if description not in findings:
                            findings.append(description)
    except Exception:
        pass
    return findings


def check_apk_structure(apk_path):
    """APK structure check — unusual files dhundo"""
    issues = []
    try:
        with zipfile.ZipFile(apk_path, 'r') as z:
            files = z.namelist()
            # Multiple DEX = obfuscation
            dex_count = sum(1 for f in files if f.endswith('.dex'))
            if dex_count > 2:
                issues.append(f"Multiple DEX files ({dex_count}) — obfuscation possible")
            # Executable files inside APK
            for f in files:
                if f.endswith(('.exe', '.sh', '.bat', '.py', '.so')):
                    issues.append(f"Suspicious embedded file: {f}")
    except Exception:
        issues.append("APK structure corrupt/invalid")
    return issues


def calculate_risk_score(permissions, dex_findings, structure_issues, hash_match):
    score = 0
    if hash_match:
        score = 100
        return score
    score += len(permissions) * 8
    score += len(dex_findings) * 10
    score += len(structure_issues) * 15
    return min(score, 100)


def scan_apk(filepath, filename):
    """Main scan function — full report return karta hai"""

    # 1. Hash check
    file_hash = get_file_hash(filepath)
    hash_match = KNOWN_MALWARE_HASHES.get(file_hash)

    # 2. Permission scan
    found_permissions = extract_permissions(filepath)

    # 3. DEX analysis
    dex_findings = scan_dex_files(filepath)

    # 4. Structure check
    structure_issues = check_apk_structure(filepath)

    # 5. Risk score
    risk_score = calculate_risk_score(
        found_permissions, dex_findings, structure_issues, hash_match
    )

    # ── Determine status ──
    if hash_match or risk_score >= 70:
        status = "MALWARE DETECTED"
        status_emoji = "🚨"
    elif risk_score >= 35:
        status = "SUSPICIOUS"
        status_emoji = "⚠️"
    else:
        status = "SAFE"
        status_emoji = "✅"

    # ── Build report message ──
    lines = [
        f"{status_emoji} *APK Scan Report*",
        f"━━━━━━━━━━━━━━━━━━━━",
        f"📄 *File:* `{filename}`",
        f"🔑 *SHA256:* `{file_hash[:20]}...`",
        f"🎯 *Risk Score:* `{risk_score}/100`",
        f"🛡️ *Status:* *{status}*",
        "",
    ]

    if hash_match:
        lines.append(f"☣️ *Known Malware:* {hash_match}")
        lines.append("")

    if found_permissions:
        lines.append("🔐 *Dangerous Permissions Found:*")
        for p in found_permissions[:8]:
            desc = DANGEROUS_PERMISSIONS.get(p, "")
            lines.append(f"  • `{p}` — {desc}")
        if len(found_permissions) > 8:
            lines.append(f"  _...aur {len(found_permissions)-8} permissions_")
        lines.append("")

    if dex_findings:
        lines.append("🔍 *Suspicious Code Patterns:*")
        for f in dex_findings[:6]:
            lines.append(f"  ⚡ {f}")
        lines.append("")

    if structure_issues:
        lines.append("📦 *Structure Issues:*")
        for i in structure_issues:
            lines.append(f"  🔶 {i}")
        lines.append("")

    if not found_permissions and not dex_findings and not structure_issues and not hash_match:
        lines.append("✅ Koi suspicious activity nahi mili!")
        lines.append("App clean lagti hai.")

    lines.append("━━━━━━━━━━━━━━━━━━━━")
    lines.append("🤖 _APK Scanner Bot by @YourUsername_")

    return {
        "message": "\n".join(lines),
        "status": status,
        "status_emoji": status_emoji,
        "risk_score": risk_score,
        "permissions": found_permissions,
        "dex_findings": dex_findings,
    }
