import re, sys

secret = "The Magic Words are Squeamish Ossifrage."

if len(sys.argv) < 2:
    sys.exit("usage: python3 score.py spectre_output1.txt [spectre_output2.txt ...]")

for path in sys.argv[1:]:
    text = open(path, encoding='utf-8', errors='replace').read()
    found = re.findall(r'(?:Success|Unclear): 0x([0-9A-Fa-f]{2})', text)
    if not found:
        print(f"{path}\n  no result lines found")
        continue
    data = bytes(int(h, 16) for h in found)
    guess = ''.join(chr(c) if 32 <= c < 127 else '?' for c in data)
    correct = sum(g == s for g, s in zip(guess, secret))
    print(f"{path}\n  {guess}\n  {correct} of {len(secret)} bytes correct")