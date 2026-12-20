# tabletop

Run the tests with `python3 -m unittest discover -s tests` from the repo root.

- Stdlib only. Tests never need Chrome, poppler, ImageMagick, pandoc, or the network.
- The repo is public. Playtest personas and examples use made-up names. Never commit a real family member's name, an address, a local path, or an email. Don't list the real names here either.
- Never send anything to a printer. Make the PDF, give its path, and `open` it only when asked.
- The engine owns all game state. Never referee from memory.
- `cards.js` must stay strict JSON inside `window.CARDS = ...;`.
- A printed set's baseline is the tag `<slug>-printed-v<version>`. Don't move or delete those tags.
- Plain prose, American spelling, Oxford comma.
