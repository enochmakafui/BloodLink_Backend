"""Ghana locations as a general (n-ary) tree: Country -> Region -> City/Town -> Area.

The lists are suggestions, not a gazetteer: people may type a town or area that is not here.
"""

# region -> city/town -> areas
_DATA = {
    "Greater Accra": {
        "Accra": ["Osu", "Labone", "Cantonments", "Airport Residential", "East Legon", "Adabraka",
                  "Dansoman", "Achimota", "Kaneshie", "Spintex"],
        "Tema": ["Community 1", "Community 25", "Sakumono"], "Madina": [], "Adenta": [],
        "Teshie": [], "Nungua": [], "Ashaiman": [], "Weija": [],
    },
    "Ashanti": {
        "Kumasi": ["Adum", "Asokwa", "Bantama", "Suame", "Tafo", "Ahodwo", "Ayigya", "Santasi"],
        "Obuasi": [], "Ejisu": [], "Mampong": [], "Konongo": [],
    },
    "Western": {"Sekondi-Takoradi": ["Market Circle", "Effia", "Anaji", "Kwesimintsim"], "Tarkwa": [], "Axim": []},
    "Western North": {"Sefwi Wiawso": [], "Bibiani": [], "Enchi": []},
    "Central": {"Cape Coast": ["Pedu", "Abura", "Amamoma"], "Winneba": [], "Kasoa": [], "Mankessim": []},
    "Eastern": {"Koforidua": ["Adweso", "Effiduase"], "Nkawkaw": [], "Suhum": [], "Akim Oda": []},
    "Volta": {"Ho": ["Bankoe", "Ahoe"], "Hohoe": [], "Keta": [], "Aflao": []},
    "Oti": {"Dambai": [], "Jasikan": [], "Nkwanta": []},
    "Northern": {"Tamale": ["Lamashegu", "Sakasaka", "Vittin", "Kalpohin"], "Yendi": [], "Savelugu": []},
    "Savannah": {"Damongo": [], "Salaga": [], "Bole": []},
    "North East": {"Nalerigu": [], "Walewale": [], "Gambaga": []},
    "Upper East": {"Bolgatanga": [], "Navrongo": [], "Bawku": []},
    "Upper West": {"Wa": [], "Lawra": [], "Tumu": []},
    "Bono": {"Sunyani": [], "Berekum": [], "Dormaa Ahenkro": []},
    "Bono East": {"Techiman": [], "Kintampo": [], "Atebubu": []},
    "Ahafo": {"Goaso": [], "Bechem": [], "Duayaw Nkwanta": []},
}


def _key(name):
    return (name or "").strip().lower()


class LocationNode:
    def __init__(self, name, level, parent=None):
        self.name = name
        self.level = level  # country | region | city | area
        self.parent = parent
        self.children = {}  # lower-cased name -> LocationNode (O(1) child lookup)

    def add_child(self, name, level):
        return self.children.setdefault(_key(name), LocationNode(name, level, self))

    def child(self, name):
        return self.children.get(_key(name))

    def find(self, *path):
        """Walk down from this node, e.g. root.find("Ashanti", "Kumasi"). None if absent."""
        node = self
        for name in path:
            node = node.child(name)
            if node is None:
                return None
        return node

    def path(self):
        """Names from the first level below the root down to this node."""
        node, names = self, []
        while node.parent is not None:
            names.append(node.name)
            node = node.parent
        return names[::-1]

    def walk(self):
        """Depth-first (pre-order) traversal."""
        yield self
        for c in self.children.values():
            yield from c.walk()

    def to_dict(self):
        return {"name": self.name, "level": self.level,
                "children": [c.to_dict() for c in self.children.values()]}


def build_tree(data=_DATA):
    root = LocationNode("Ghana", "country")
    for region, cities in data.items():
        r = root.add_child(region, "region")
        for city, areas in cities.items():
            c = r.add_child(city, "city")
            for area in areas:
                c.add_child(area, "area")
    return root


TREE = build_tree()


def closeness(a, b):
    """Depth of the lowest common ancestor of two (region, city, area) locations.

    0 = different regions, 1 = same region, 2 = same city/town, 3 = same area.
    Places typed by hand (not in TREE) are treated as extra branches, compared by name.
    """
    depth = 0
    for x, y in zip(a, b):
        if not _key(x) or _key(x) != _key(y):
            break
        depth += 1
    return depth
