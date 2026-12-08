# Third-party notices

## SWIP upstream code (MIT)

The reachability generator and the SWIP and twin-network transformations in src/swipbench.py are our reimplementation after reading https://github.com/EVIEHub/swip at commit 8d4b799 (MIT license). No upstream file is copied into this package.

## Unslop (CC BY 4.0)

The site's design review (website/UNSLOP_REVIEW.md) follows the signs list and passes of unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), commit 620163e, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No unslop text or code is shipped in the site.

## Site build tools

The site is built with Vite and TypeScript (both MIT), installed as development dependencies from npm; they are not part of the published pages beyond the bundled output.

## Python dependencies

problog 2.2.6 (Apache 2.0), PySDD 1.0.7 (Apache 2.0), networkx 3.4.2 (BSD), numpy 2.2.6 (BSD) and pytest 8.3.5 (MIT) are installed from PyPI by environment/uv.lock and not redistributed here. Their licenses ship with each package.
