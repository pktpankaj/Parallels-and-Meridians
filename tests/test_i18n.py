import sys

import pytest
from django.conf import settings

from apps.agents import runtime

sys.path.insert(0, str(settings.BASE_DIR / "scripts"))
import messages


def test_translations_are_complete_and_safe():
    assert messages.check() == []


@pytest.mark.parametrize(
    ("language", "word"),
    [
        ("fr", "Approbations"),
        ("es", "Aprobaciones"),
        ("it", "Approvazioni"),
        ("de", "Genehmigungen"),
    ],
)
def test_shell_speaks_every_launch_language(world, language, word):
    client = world.client(world.owner)
    client.post("/language/setlang/", {"language": language, "next": "/"})
    page = client.get("/").content.decode()
    assert f'<html lang="{language}"' in page
    assert word in page


def test_agent_results_use_the_delegators_language(tenant):
    from django.utils.translation import override

    with override("de"):
        run, _ = runtime.start(
            tenant.access(tenant.manager), "design.refresh_brand", {"accent": "#7775D8"}, "de-1"
        )
    runtime.advance(run.pk)  # A worker has no request language of its own.
    assert run.steps.get(position=0).result["summary"] == "Alle Kontrastprüfungen bestanden."
