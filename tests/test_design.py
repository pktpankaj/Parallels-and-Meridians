import colorsys

import pytest

from apps.agents.registry import Actor
from apps.core.errors import ConflictError, DomainError
from apps.design import color, services


def test_contrast_matches_wcag_reference_values():
    assert color.contrast("#000000", "#FFFFFF") == pytest.approx(21)
    assert color.contrast("#777777", "#FFFFFF") == pytest.approx(4.48, abs=0.01)


def test_brand_lavender_is_fine_for_graphics_but_not_for_text():
    assert 3 <= color.contrast(color.BRAND_ACCENT, "#FFFFFF") < 4.5
    assert color.audit(color.BRAND_ACCENT)["passed"]


def test_every_suggestion_and_text_role_passes():
    for hue in range(0, 360, 15):
        for light in (0.05, 0.3, 0.5, 0.7, 0.95):
            rgb = colorsys.hls_to_rgb(hue / 360, light, 0.9)
            accent = "#" + "".join(f"{round(c * 255):02X}" for c in rgb)
            assert color.audit(color.suggest(accent))["passed"], accent


@pytest.mark.parametrize("value", ["red", "#777", "#GGGGGG", "#7775D8;}body{", "", None])
def test_invalid_colours_are_refused(value):
    with pytest.raises(ValueError):
        color.normalize(value)


def test_publish_restore_and_stale_draft(tenant):
    actor = Actor(tenant.access(tenant.owner))
    first = services.publish(actor, services.create_draft(actor, accent="#7775D8"))
    stale = services.create_draft(actor, accent="#5B59BD")
    second = services.publish(actor, services.create_draft(actor, accent="#2F7D6B"))
    assert services.live_version(tenant.org) == second
    with pytest.raises(ConflictError):
        services.publish(actor, stale)
    with pytest.raises(ConflictError):
        services.restore(actor, stale)
    services.restore(actor, first)
    assert services.live_version(tenant.org) == first


def test_weak_colour_cannot_be_published(tenant):
    actor = Actor(tenant.access(tenant.owner))
    draft = services.create_draft(actor, accent="#FFE070")
    with pytest.raises(DomainError) as error:
        services.publish(actor, draft)
    assert error.value.code == "contrast_failed"
    assert services.live_version(tenant.org) is None


def test_theme_css_is_tenant_specific_and_switchable(world):
    client = world.client(world.owner)
    client.post("/platform/design/draft/", {"accent": "#2F7D6B", "density": "compact"})
    from apps.design.models import ThemeVersion

    version = ThemeVersion.all_tenants.get()
    client.post("/platform/design/publish/", {"version": str(version.public_id)})
    assert b"#2F7D6B" in client.get("/theme.css").content
    assert b'data-density="compact"' in client.get("/").content
    assert b"#2F7D6B" not in world.client(world.outsider).get("/theme.css").content
    client.post("/platform/switches/", {"flag": "design.tenant_theme", "enabled": "false"})
    assert b"#2F7D6B" not in client.get("/theme.css").content
