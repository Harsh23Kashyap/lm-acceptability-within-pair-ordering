# Third-party notices

## Unslop (design review guidance)

The site's design review followed Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), licensed under CC BY 4.0, read at commit 620163e: its skill file and its list of signs (`skills/unslop/references/signs.md`). No Unslop text or code is copied into this package; `website/UNSLOP_REVIEW.md` records the review it guided. License: https://creativecommons.org/licenses/by/4.0/

## Fonts bundled in website/dist

- Charis SIL, Copyright (c) 1997-2022 SIL International, under the SIL Open Font License 1.1. Bundled from the npm package @fontsource/charis-sil 5.3.0 (latin subset, weight 400). License text: `website/public/licenses/charis-sil/LICENSE`.
- Source Sans 3, under the SIL Open Font License 1.1. Bundled from the npm package @fontsource/source-sans-3 5.3.1 (latin subset, weights 400 and 600). License text with its copyright line: `website/public/licenses/source-sans-3/LICENSE`.

## Build tools (not shipped)

Vite and TypeScript build the site from `website/package.json` and `website/package-lock.json`; they are development dependencies under their own licenses (MIT and Apache-2.0) and are not copied into this package.

## Python environment (not shipped)

The 62 packages pinned in `environment/uv.lock` (torch, transformers, tokenizers, numpy, pytest and their dependencies) are installed by uv under their own licenses and are not copied into this package.

## Sources used but not copied

- The authors' repository, github.com/lindiatjuatja/morcela at commit 1897ab59c3c26c7e4de6d6614517d7d4cff2926f, has no license file. Its scripts, minimal pairs and unigram table are kept in `private/` and only aggregate results appear in public files.
- EleutherAI Pythia checkpoints (apache-2.0) are read from the shared model cache and are not redistributed here.
