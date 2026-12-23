"""Ask for the human transfer number (hidden while typing) and save it in .env, which is never committed."""
import getpass, re, sys
from common import ROOT


def clean(text):
    d = re.sub(r"\D", "", text)
    d = d[2:] if len(d) == 12 and d.startswith("91") else d[1:] if len(d) == 11 and d.startswith("0") else d
    return "+91" + d if re.fullmatch(r"[6-9]\d{9}", d) else None


def save(path, number):
    lines = [l for l in path.read_text().splitlines() if not l.strip().startswith("TRANSFER_NUMBER")]
    path.write_text("\n".join(lines + [f"TRANSFER_NUMBER={number}"]) + "\n")


if __name__ == "__main__":
    for _ in range(3):
        number = clean(getpass.getpass("Type your 10-digit mobile number, then press Enter (it stays hidden): "))
        if number:
            save(ROOT / ".env", number)
            sys.exit("Saved. Close the .env window in TextEdit WITHOUT saving, then type done in Claude.")
        print("That was not a 10-digit Indian mobile number. Please try again.")
    sys.exit("Not saved.")
