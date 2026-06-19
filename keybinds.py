from libqtile import qtile
from libqtile.config import Key, Group
from libqtile.lazy import lazy
from libqtile.utils import guess_terminal
from typing import List
import yaml


class Config:
    def __init__(self, cfg_dir: str) -> None:
        """
        A configuration for keybinds.
        
        Args:
            cfg_dir (str): File path for qtile_config.yaml

        Returns:
            None
        """
        try:
            with open(cfg_dir, "r") as f:
                self.cfg = yaml.safe_load(f)
        except:
            self.cfg = {}

        key_cfg = self.cfg.get("keybinds", {})
        self.mod = key_cfg.get("mod", "mod4")
        self.defaults = self.cfg.get("defaults", {})


cfg = Config("/home/juheon727/.config/qtile/qtile_config.yaml")


def make_base_keylist() -> List[Key]:
    """
    Initializes a list of keybinds for QTile.

    Args:
        None

    Returns:
        keys (list): A list of keybind settings.
    """
    mod = cfg.mod
    try:
        terminal = cfg.defaults["terminal"]
    except:
        terminal = guess_terminal()

    keys = [
        # A list of available commands that can be bound to keys can be found
        # at https://docs.qtile.org/en/latest/manual/config/lazy.html
        # Switch between windows
        Key([mod], "h", lazy.layout.left(), desc="Move focus to left"),
        Key([mod], "l", lazy.layout.right(), desc="Move focus to right"),
        Key([mod], "j", lazy.layout.down(), desc="Move focus down"),
        Key([mod], "k", lazy.layout.up(), desc="Move focus up"),
        Key([mod], "space", lazy.layout.next(), desc="Move window focus to other window"),
        # Move windows between left/right columns or move up/down in current stack.
        # Moving out of range in Columns layout will create new column.
        Key([mod, "shift"], "h", lazy.layout.shuffle_left(), desc="Move window to the left"),
        Key([mod, "shift"], "l", lazy.layout.shuffle_right(), desc="Move window to the right"),
        Key([mod, "shift"], "j", lazy.layout.shuffle_down(), desc="Move window down"),
        Key([mod, "shift"], "k", lazy.layout.shuffle_up(), desc="Move window up"),
        # Grow windows. If current window is on the edge of screen and direction
        # will be to screen edge - window would shrink.
        Key([mod, "control"], "h", lazy.layout.grow_left(), desc="Grow window to the left"),
        Key([mod, "control"], "l", lazy.layout.grow_right(), desc="Grow window to the right"),
        Key([mod, "control"], "j", lazy.layout.grow_down(), desc="Grow window down"),
        Key([mod, "control"], "k", lazy.layout.grow_up(), desc="Grow window up"),
        Key([mod], "n", lazy.layout.normalize(), desc="Reset all window sizes"),
        # Toggle between split and unsplit sides of stack.
        # Split = all windows displayed
        # Unsplit = 1 window displayed, like Max layout, but still with
        # multiple stack panes
        Key(
            [mod, "shift"],
            "Return",
            lazy.layout.toggle_split(),
            desc="Toggle between split and unsplit sides of stack",
        ),
        Key([mod], "Return", lazy.spawn(terminal), desc="Launch terminal"),
        # Toggle between different layouts as defined below
        Key([mod], "Tab", lazy.next_layout(), desc="Toggle between layouts"),
        Key([mod], "w", lazy.window.kill(), desc="Kill focused window"),
        Key(
            [mod],
            "f",
            lazy.window.toggle_fullscreen(),
            desc="Toggle fullscreen on the focused window",
        ),
        Key([mod], "t", lazy.window.toggle_floating(), desc="Toggle floating on the focused window"),
        Key([mod, "control"], "r", lazy.reload_config(), desc="Reload the config"),
        Key([mod, "control"], "q", lazy.shutdown(), desc="Shutdown Qtile"),
        Key([mod], "r", lazy.spawncmd(), desc="Spawn a command using a prompt widget"),
        Key([mod], "i", lazy.spawn(cfg.defaults.get("browser", "")), desc="Spawn a web browser"),
        Key([mod], "s", lazy.spawn("lximage-qt --screenshot"), desc="Take screenshot of the current screen")
    ]

    return keys


def append_vts(keys: List[Key]) -> None:
    for vt in range(1, 8):
        keys.append(
            Key(
                ["control", "mod1"],
                f"f{vt}",
                lazy.core.change_vt(vt).when(func=lambda: qtile.core.name == "wayland"),
                desc=f"Switch to VT{vt}",
            )
        )

def append_desktops(keys: List[Key]) -> None:
    mod = cfg.mod
    groups = [Group(i) for i in "123456789"]

    for i in groups:
        keys.extend(
            [
                # mod + group number = switch to group
                Key(
                    [mod],
                    i.name,
                    lazy.group[i.name].toscreen(),
                    desc=f"Switch to group {i.name}",
                ),
                # mod + shift + group number = switch to & move focused window to group
                Key(
                    [mod, "shift"],
                    i.name,
                    lazy.window.togroup(i.name, switch_group=True),
                    desc=f"Switch to & move focused window to group {i.name}",
                ),
                # Or, use below if you prefer not to switch to that group.
                # # mod + shift + group number = move focused window to group
                # Key([mod, "shift"], i.name, lazy.window.togroup(i.name),
                #     desc="move focused window to group {}".format(i.name)),
            ]
        )

def make_keylist():
    keys = make_base_keylist()
    append_vts(keys)
    append_desktops(keys)
    return keys