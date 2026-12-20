"""Load a game's engine package from games/<slug>/engine/ and build a Game instance."""

import importlib.util
import sys

from .core import resolve_game_dir


def load_game(game_dir):
    game_dir = resolve_game_dir(game_dir)
    slug = game_dir.name
    name = "tabletop_game_" + slug.replace("-", "_")
    if name in sys.modules:
        return sys.modules[name]
    engine = game_dir / "engine"
    spec = importlib.util.spec_from_file_location(
        name, engine / "__init__.py", submodule_search_locations=[str(engine)]
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    module.GAME_DIR = game_dir
    return module


def load(arg, data=None):
    """Return (engine module, Game instance) for a game folder name or path."""
    game_dir = resolve_game_dir(arg)
    module = load_game(game_dir)
    content = module.load_content(game_dir, data)
    return module, module.Game(content)
