"""Where the golf-cart checkout is.

The tools read and write files of the checkout (config/initial_poses, data/,
the vehicle description), not of the install space.
"""

import os
from pathlib import Path


def repo_root() -> Path:
    """GOLFCART_REPO_ROOT (scripts/env.sh), else the tree this file is linked from."""
    env = os.environ.get('GOLFCART_REPO_ROOT')
    if env:
        return Path(env)
    for parent in Path(__file__).resolve().parents:
        if (parent / 'versions.yaml').is_file():
            return parent
    raise RuntimeError('golf-cart checkout not found: source scripts/env.sh')
