import asyncio

# Animation frames for loading effect
SCAN_FRAMES = [
    "⬜⬜⬜⬜⬜",
    "🟥⬜⬜⬜⬜",
    "🟥🟧⬜⬜⬜",
    "🟥🟧🟨⬜⬜",
    "🟥🟧🟨🟩⬜",
    "🟥🟧🟨🟩🟦",
]

SCAN_STEPS = [
    ("📥", "File download ho rahi hai..."),
    ("🔍", "APK structure check ho raha hai..."),
    ("📋", "Permissions analyse ho rahi hain..."),
    ("🧬", "DEX code scan ho raha hai..."),
    ("🌐", "Network calls check ho rahi hain..."),
    ("🔐", "Encryption patterns dhundh rahe hain..."),
    ("🦠", "Malware signatures match ho rahi hain..."),
    ("📊", "Risk score calculate ho raha hai..."),
    ("✅", "Report tayyar ho rahi hai..."),
]


async def send_animated_progress(message, filename):
    """
    Animated scanning progress — step by step update karta hai
    """
    for i, (emoji, step_text) in enumerate(SCAN_STEPS):
        bar = SCAN_FRAMES[min(i, len(SCAN_FRAMES) - 1)]
        progress_pct = int((i + 1) / len(SCAN_STEPS) * 100)

        text = (
            f"🔬 *APK Scan Chal Raha Hai...*\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"📄 File: `{filename}`\n\n"
            f"{bar} `{progress_pct}%`\n\n"
            f"{emoji} _{step_text}_\n\n"
            f"⏳ _Kripya wait karein..._"
        )

        try:
            await message.edit_text(text, parse_mode="Markdown")
        except Exception:
            pass

        await asyncio.sleep(1.2)

    # Final "almost done" frame
    try:
        await message.edit_text(
            f"🔬 *Scan Complete! Report ban rahi hai...*\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"📄 File: `{filename}`\n\n"
            f"🟥🟧🟨🟩🟦 `100%`\n\n"
            f"📊 _Final report tayyar ho rahi hai..._",
            parse_mode="Markdown"
        )
    except Exception:
        pass

    await asyncio.sleep(0.8)
