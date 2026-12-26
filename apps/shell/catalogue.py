"""The 40 locked modules, their navigation group, access rules and real build state.

Names come from the canonical screen architecture document (see `sync_catalogue`). Build state
comes only from BUILT below, which tests check against real routes. A module is never shown as
available because a document mentions it.
"""

import json
from dataclasses import dataclass
from pathlib import Path

from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from apps.access.catalogue import Perm

AVAILABLE, FOUNDATION, PLANNED = "available", "foundation", "planned"
STATE_LABELS = {
    AVAILABLE: gettext_lazy("Available"),
    FOUNDATION: gettext_lazy("Foundation"),
    PLANNED: gettext_lazy("Planned"),
}

# (module, canonical screen name): (state, route). FOUNDATION means M01 ships a working minimum
# that the owning module still has to complete.
BUILT = {
    ("M01", "Application shell"): (AVAILABLE, "home"),
    ("M01", "Design system studio"): (AVAILABLE, "design-studio"),
    ("M01", "Component showcase"): (AVAILABLE, "components"),
    ("M01", "Developer diagnostics"): (AVAILABLE, "diagnostics"),
    ("M01", "Feature inventory"): (AVAILABLE, "inventory"),
    ("M02", "Sign in"): (FOUNDATION, "login"),
    ("M03", "Organization switcher"): (FOUNDATION, "home"),
    ("M07", "Task/approval inbox"): (FOUNDATION, "approvals"),
    ("M07", "Activity/audit"): (FOUNDATION, "activity"),
    ("M30", "AI Agent Workspace"): (FOUNDATION, "agents"),
    ("M30", "Task delegation"): (FOUNDATION, "agents"),
    ("M30", "Execution monitor"): (FOUNDATION, "agents"),
    ("M30", "Approval queue"): (FOUNDATION, "approvals"),
}


@dataclass(frozen=True)
class Group:
    key: str
    label: object
    icon: str
    permission: str
    modules: tuple[int, ...]


GROUPS = [
    Group("people", gettext_lazy("People"), "people", Perm.PEOPLE, tuple(range(8, 14))),
    Group(
        "commercial",
        gettext_lazy("Commercial"),
        "commercial",
        Perm.COMMERCIAL,
        tuple(range(14, 19)),
    ),
    Group(
        "operations",
        gettext_lazy("Operations"),
        "operations",
        Perm.OPERATIONS,
        tuple(range(19, 26)),
    ),
    Group(
        "customers",
        gettext_lazy("Customers & Automation"),
        "customers",
        Perm.CUSTOMERS,
        tuple(range(26, 29)),
    ),
    Group(
        "intelligence",
        gettext_lazy("Intelligence & Agents"),
        "intelligence",
        Perm.INTELLIGENCE,
        tuple(range(29, 32)),
    ),
    Group("talent", "PnM Talent", "talent", Perm.TALENT, tuple(range(36, 41))),
    Group(
        "platform",
        gettext_lazy("Settings & Platform"),
        "platform",
        Perm.PLATFORM,
        (*range(1, 8), *range(32, 36)),
    ),
]

_FEATURES = {
    "people.core": (8, 13),
    "people.advanced": (9, 10, 11, 12),
    "commercial.core": (14, 15, 17),
    "commercial.advanced": (16, 18),
    "operations.core": (24,),
    "operations.advanced": (19, 20, 21, 22, 23, 25),
    "customers.portal": (26,),
    "automation.core": (27,),
    "integrations.core": (28,),
    "intelligence.advanced": (29, 31),
    "agents.core": (30,),
    "talent.membership": tuple(range(36, 41)),
    "platform.core": (*range(1, 8), *range(32, 36)),
}
_FEATURE_BY_MODULE = {n: key for key, numbers in _FEATURES.items() for n in numbers}
_GROUP_BY_MODULE = {n: group for group in GROUPS for n in group.modules}


@dataclass(frozen=True)
class Module:
    code: str
    name: str
    area: str
    label: str
    screens: tuple[str, ...]
    subscreens: str
    journey: str

    @property
    def number(self):
        return int(self.code[1:])

    @property
    def group(self):
        return _GROUP_BY_MODULE[self.number]

    @property
    def permission(self):
        return self.group.permission

    @property
    def feature(self):
        return _FEATURE_BY_MODULE[self.number]

    @property
    def nav_label(self):
        return _(self.label)

    @property
    def state(self):
        states = {self.screen_state(screen)[0] for screen in self.screens}
        if states == {AVAILABLE}:
            return AVAILABLE
        return PLANNED if states == {PLANNED} else FOUNDATION

    @property
    def state_label(self):
        return STATE_LABELS[self.state]

    def screen_state(self, screen):
        return BUILT.get((self.code, screen), (PLANNED, ""))

    def screen_rows(self):
        rows = []
        for screen in self.screens:
            state, route = self.screen_state(screen)
            rows.append(
                {
                    "screen": screen,
                    "module": self,
                    "area": self.area,
                    "state": state,
                    "state_label": STATE_LABELS[state],
                    "route": route,
                }
            )
        return rows


_DATA = json.loads((Path(__file__).parent / "catalogue.json").read_text(encoding="utf-8"))
MODULES = {item["code"]: Module(**{**item, "screens": tuple(item["screens"])}) for item in _DATA}


def navigation(access):
    """Groups the person may see. Locked modules stay discoverable, denied ones do not appear."""
    groups = []
    for group in GROUPS:
        if not access.can(group.permission):
            continue
        # M01's screens have their own links, so listing the module too would repeat them.
        items = [MODULES[f"M{number:02d}"] for number in group.modules if number != 1]
        groups.append(
            {
                "group": group,
                "items": [
                    {"module": module, "access": access.feature_state(module.feature).value}
                    for module in items
                ],
            }
        )
    return groups
