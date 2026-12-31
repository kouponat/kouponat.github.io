#!/usr/bin/env python3
"""Append a sentence to the Nth paragraph of an English page.

    python3 tools/parity_add.py en/lusha.html 4 "A Ruby Pro laser at 799 SAR ..."

Paragraph 0 is the first <p> in the file. Used by the money parity pass so the
English sentence lands where the Arabic one sits, without matching on text that
HTML tags can split.
"""
import io, re, sys

path, idx, text = sys.argv[1], int(sys.argv[2]), sys.argv[3]
s = io.open(path, encoding="utf-8").read()
starts = [m for m in re.finditer(r"<p[^>]*>", s)]
if idx >= len(starts):
    sys.exit("only %d paragraphs in %s" % (len(starts), path))
start = starts[idx].end()
end = s.find("</p>", start)
s = s[:end] + " " + text + s[end:]
io.open(path, "w", encoding="utf-8").write(s)
print("added to", path, "paragraph", idx)
