from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _

from apps.access.intent import FIELD
from apps.agents.registry import AGENTS

register = template.Library()

# Original 20x20 stroke icons, drawn for this product.
ICONS = {
    "home": "M3 9l7-6 7 6v8h-5v-5H8v5H3z",
    "people": "M7 9a3 3 0 100-6 3 3 0 000 6zM2 17c0-3 2-5 5-5s5 2 5 5M13 4a3 3 0 010 5M14 12c2.5.5 4 2.3 4 5",
    "commercial": "M3 16l5-6 3 3 6-8M13 5h4v4",
    "operations": "M3 7l7-4 7 4v6l-7 4-7-4zM3 7l7 4 7-4M10 11v6",
    "customers": "M3 4h14v9H9l-4 4v-4H3z",
    "intelligence": "M10 2v3M10 15v3M2 10h3M15 10h3M10 6l1.2 2.8L14 10l-2.8 1.2L10 14l-1.2-2.8L6 10l2.8-1.2z",
    "talent": "M10 3l2 4.5 5 .5-3.7 3.3 1 4.7-4.3-2.5L5.7 16l1-4.7L3 8l5-.5z",
    "platform": "M3 6h8M15 6h2M3 14h2M9 14h8M13 8a2 2 0 100-4 2 2 0 000 4zM7 16a2 2 0 100-4 2 2 0 000 4z",
    "search": "M9 15A6 6 0 109 3a6 6 0 000 12zM14 14l3 3",
    "lock": "M5 9h10v8H5zM7 9V6a3 3 0 016 0v3",
    "agent": "M4 7h12v9H4zM10 7V4M8 11v1M12 11v1M2 10v3M18 10v3",
    "approve": "M10 18a8 8 0 100-16 8 8 0 000 16zM6.5 10l2.5 2.5 4.5-5",
    "activity": "M2 10h4l2-6 4 12 2-6h4",
    "menu": "M3 5h14M3 10h14M3 15h14",
    "close": "M5 5l10 10M15 5L5 15",
    "chevron": "M7 5l5 5-5 5",
    "collapse": "M3 3h14v14H3zM8 3v14M13 8l-2 2 2 2",
    "check": "M4 10l4 4 8-8",
    "alert": "M10 3l8 14H2zM10 8v4M10 14.5v.5",
    "clock": "M10 18a8 8 0 100-16 8 8 0 000 16zM10 6v4l3 2",
    "skip": "M5 10h10",
    "globe": "M10 18a8 8 0 100-16 8 8 0 000 16zM2 10h16M10 2c5 5 5 11 0 16M10 2c-5 5-5 11 0 16",
    "contrast": "M10 18a8 8 0 100-16 8 8 0 000 16zM10 2v16M10 6h4.5M10 10h6M10 14h4.5",
}
STATUS = {
    "available": ("ok", "check"),
    "completed": ("ok", "check"),
    "succeeded": ("ok", "check"),
    "approved": ("ok", "check"),
    "ok": ("ok", "check"),
    "foundation": ("info", "activity"),
    "queued": ("info", "clock"),
    "running": ("info", "activity"),
    "awaiting_approval": ("warn", "clock"),
    "warning": ("warn", "alert"),
    "partial": ("warn", "alert"),
    "failed": ("bad", "alert"),
    "rejected": ("bad", "close"),
}


@register.simple_tag(takes_context=True)
def acting_for(context):
    """Put in every form that changes tenant data. See apps/access/intent.py."""
    return format_html(
        '<input type="hidden" name="{}" value="{}">',
        FIELD,
        context["access"].organization.public_id,
    )


@register.simple_tag
def icon(name, size=18):
    return format_html(
        '<svg class="icon" width="{0}" height="{0}" viewBox="0 0 20 20" aria-hidden="true">'
        '<path d="{1}"/></svg>',
        size,
        mark_safe(ICONS[name]),  # noqa: S308 - constant from this file
    )


@register.simple_tag
def status(value, label):
    """Status always pairs an icon and words, so colour is never the only signal."""
    tone, glyph = STATUS.get(str(value), ("quiet", "skip"))
    return format_html('<span class="chip chip-{}">{}{}</span>', tone, icon(glyph, 14), label)


@register.simple_tag
def swatch(color, size=20):
    return format_html(
        '<svg class="swatch" width="{0}" height="{0}" viewBox="0 0 20 20" aria-hidden="true">'
        '<rect width="20" height="20" rx="4" fill="{1}"/></svg>',
        size,
        color,
    )


@register.filter
def has(mapping, key):
    return bool(mapping and key in mapping)


EVENTS = {
    "agents.run.delegated": _("Work delegated"),
    "agents.run.completed": _("Work completed"),
    "agents.run.failed": _("Work stopped by a problem"),
    "agents.run.cancelled": _("Work stopped by a person"),
    "agents.run.retried": _("Failed step retried"),
    "agents.step.succeeded": _("Step completed"),
    "agents.approval.requested": _("Approval requested"),
    "agents.approval.approved": _("Change approved"),
    "agents.approval.rejected": _("Change rejected"),
    "design.theme.drafted": _("Theme draft created"),
    "design.theme.published": _("Theme published"),
    "design.theme.restored": _("Earlier theme restored"),
    "platform.flag.changed": _("Operational switch changed"),
}


@register.filter
def event_label(event):
    return EVENTS.get(event.action, event.action)


@register.filter
def agent_name(record):
    """Works for anything that stores an agent_key."""
    agent = AGENTS.get(record.agent_key)
    return agent.name if agent else record.agent_key
