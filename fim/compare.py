def compare(old, new, errors=()):
    def unreadable(name):
        return any(e == "." or name == e or name.startswith(e + "/") for e in errors)

    return {
        "added": sorted(new.keys() - old.keys()),
        "modified": sorted(k for k in old.keys() & new.keys() if old[k] != new[k]),
        "deleted": sorted(k for k in old.keys() - new.keys() if not unreadable(k)),
        "unreadable": sorted(errors),
    }
