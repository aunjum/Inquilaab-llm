"""
Quick diagnostic script to test transcribe_youtube.py paths
"""
from pathlib import Path

print("🔍 Path Diagnostic:")
print(f"   Current file: {__file__}")
print(f"   Parent (root): {Path(__file__).parent}")
print(f"   link.txt path: {Path(__file__).parent / 'link.txt'}")
print(f"   link.txt exists: {(Path(__file__).parent / 'link.txt').exists()}")

link_file = Path(__file__).parent / "link.txt"
if link_file.exists():
    with open(link_file, 'r', encoding='utf-8') as f:
        content = f.read()
    print(f"\n📄 link.txt contents:")
    print(content)
else:
    print("\n❌ link.txt not found!")

