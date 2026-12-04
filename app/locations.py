"""Ghana locations as a general (n-ary) tree: Country -> Region -> City/Town -> Area.

Region and city/town must come from this tree. Areas are suggestions: any area name is accepted.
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


# region -> district capitals (source: https://en.wikipedia.org/wiki/Districts_of_Ghana)
_DISTRICT_CAPITALS = {
    "Ahafo": "Goaso, Kukuom, Kenyasi, Hwidiem, Duayaw Nkwanta, Bechem",
    "Ashanti": "Adansi Asokwa, Fomena, New Edubiase, Boamang, Kodie, Tepa, Adugyama, Mankranso, Akrofuom, Jacobu, Manso Nkwanta, Manso Adubia, Konongo, Agogo, Juaso, Asokore Mampong, Asokwa, Twedie, Nyinahin, Nkawie, Barekese, Bekwai, Asiwa, Kuntanase, Ejisu, Ejura, Juaben, Kumasi, Mamponteng, Kwadaso, Mampong, Tutuka, Obuasi, Offinso, Akomadan, Oforikrom, Old Tafo, Drobonso, Nsuta, Effiduase, Kumawu, Agona, Suame",
    "Bono": "Banda Ahenkro, Berekum, Jinijini, Dormaa Ahenkro, Wamfie, Nkrankwanta, Sampa, Drobo, Sunyani, Odumase, Nsawkaw, Wenchi",
    "Bono East": "Atebubu, Kintampo, Jema, Busunya, Nkoranza, Yeji, Prang, Kajaji, Kwame Danso, Techiman, Tuobodom",
    "Central": "Abura-Dunkwa, Nsaba, Agona Swedru, Ajumako, Breman Asikuma, Assin Foso, Assin Bereku, Nsuaem Kyekyewere, Kasoa, Awutu Breku, Cape Coast, Winneba, Esakyir, Potsin, Afransi, Apam, Elmina, Saltpond, Twifo Praso, Hemang, Dunkwa-on-Offin, Diaso, Mankessim",
    "Eastern": "Kukurantumi, Kibi, Achiase, Akropong, Aburi, Ofoase, Manso, Atimpoku, Anyinam, Kwabeng, Coaltar, Akim Oda, New Abirem, Akim Swedru, Akwatia, Begoro, Osino, Kade, Donkorkrom, Tease, Abetifi, Mpraeso, Nkawkaw, Krobo Odumase, Effiduase, Koforidua, Nsawam, Adukrom, Suhum, Asesewa, Adeiso, Asamankese, Somanya",
    "Greater Accra": "Lartebiokorshie, Darkuman, Dansoman, Accra, Ada Foah, Sege, Adenta, Ashaiman, Kokomlemle, Nima, Accra New Town, Dzorwulu, Sowutuom, Abokobi, Amomole, Ngleshie Amanfro, Amasaman, Osu, Kpone, Nungua, La, Madina, Teshie, Prampram, Tesano, Dodowa, Tema, Tema Community 18, Weija",
    "Northern": "Gushegu, Karaga, Kpandai, Kumbungu, Sang, Nanton, Bimbilla, Wulensi, Saboba, Sagnarigu, Savelugu, Tamale, Tatale, Tolon, Yendi, Zabzugu",
    "North East": "Bunkpurugu, Chereponi, Nalerigu, Yagaba, Walewale, Yunyoo, Gambaga",
    "Oti": "Nkonya Ahenkro, Likpe-Mate, Jasikan, Kadjebi, Dambai, Chinderi, Kete Krachi, Kpassa, Nkwanta",
    "Savannah": "Bole, Buipe, Salaga, Daboya, Kpalbe, Sawla, Damongo",
    "Upper East": "Bawku, Zebilla, Binduri, Zuarungu, Bolgatanga, Bongo, Sandema, Fumbisi, Garu, Navrongo, Paga, Nangodi, Pusiga, Tongo, Tempane",
    "Upper West": "Issa, Jirapa, Lambussie, Lawra, Nadowli, Nandom, Tumu, Gwollu, Funsi, Wa, Wechiau",
    "Volta": "Adaklu Waya, Ve Golokwati, Kpetoe, Ave-Dakpa, Akatsi, Anloga, Adidome, Ho, Dzolokpuita, Hohoe, Keta, Dzodze, Denu, Kpando, Anfoega, Battor Dugame, Kpeve, Sogakope, Aflao",
    "Western": "Agona Ahanta, Manso Amenfi, Asankragua, Kwesimintsim, Nkroful, Half Assini, Mpohor, Axim, Prestea, Sekondi-Takoradi, Shama, Tarkwa, Wassa-Akropong, Daboase",
    "Western North": "Enchi, Sefwi Adabokrom, Essam-Debiso, Bibiani, Sefwi Bodi, Juaboso, Sefwi Akontombra, Sefwi Wiawso, Dadieso",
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
    for region, towns in _DISTRICT_CAPITALS.items():
        r = root.add_child(region, "region")
        for town in towns.split(", "):
            r.add_child(town, "city")  # no-op if already listed above
    for r in root.children.values():
        r.children = dict(sorted(r.children.items()))  # alphabetical, for dropdowns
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
