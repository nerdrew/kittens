from kittens.tui.handler import result_handler


def ordered_windows(boss, from_os_window_id):
    """Every window kitty knows about, in the order we want to search them.

    Within an OS window, tabs come in tab-bar order and windows in layout
    order. OS windows are rotated so the one we were invoked from comes first,
    which keeps bells in the current OS window ahead of bells elsewhere.
    """
    os_window_ids = list(boss.os_window_map)
    if from_os_window_id in os_window_ids:
        i = os_window_ids.index(from_os_window_id)
        os_window_ids = os_window_ids[i:] + os_window_ids[:i]

    for os_window_id in os_window_ids:
        for tab in boss.os_window_map[os_window_id]:
            yield from tab


@result_handler(no_ui=True)
def handle_result(args, answer, target_window_id, boss):
    here = boss.window_id_map.get(target_window_id)
    windows = list(ordered_windows(boss, getattr(here, 'os_window_id', None)))

    # Rotate so the search starts just past the window we were invoked from and
    # wraps all the way around back to it.
    i = next((i for i, w in enumerate(windows) if w.id == target_window_id), -1)
    windows = windows[i + 1:] + windows[:i + 1]

    nxt = next((w for w in windows if w.needs_attention), None)
    if nxt is None:
        return

    # switch_os_window_if_needed is what actually raises and focuses another OS
    # window; without it the tab is merely made active in the background.
    boss.set_active_window(nxt, switch_os_window_if_needed=True)


def main(args):
    # Required to exist, but never runs because of no_ui=True.
    pass
