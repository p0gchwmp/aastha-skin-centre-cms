from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from django.test import SimpleTestCase


class HomepageInteractionRuntimeTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.root = Path(__file__).resolve().parents[1]
        cls.script = cls.root / "home" / "static" / "js" / "editorial-v37-home.js"
        cls.template = cls.root / "home" / "templates" / "home" / "editorial_v37" / "homepage.html"
        cls.source = cls.script.read_text(encoding="utf-8")
        cls.homepage = cls.template.read_text(encoding="utf-8")

    def test_homepage_runtime_has_a_valid_node_syntax(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node is not installed in this test environment")
        result = subprocess.run(
            [node, "--check", str(self.script)],
            cwd=self.root,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_concern_explorer_keeps_stateful_keyboard_and_touch_contract(self):
        for contract in (
            'setAttribute("role", "tab")',
            'setAttribute("aria-controls", stage.id)',
            'stage.setAttribute("aria-live", "polite")',
            'stage.dataset.v37ConcernState',
            'stage.dataset.v37ConcernDirection',
            'touchstart',
            'touchend',
            'Math.abs(deltaX) <= Math.abs(deltaY)',
            'focus({ preventScroll: true })',
            'notifyMotion(stage, "swap")',
        ):
            with self.subTest(contract=contract):
                self.assertIn(contract, self.source)

    def test_process_story_uses_scoped_native_scroll_choreography(self):
        for contract in (
            'root.querySelector("#approach .process-stage")',
            'v37-process-progress',
            'window.addEventListener("scroll", scheduleStoryProgress, { passive: true })',
            'requestAnimationFrame',
            'chapter.querySelector("h3")',
            'translate3d(0, ${drift.toFixed(2)}px, 0)',
            'chapter.scrollIntoView({',
            'behavior: reducedMotion ? "auto" : "smooth"',
            'if (changed) notifyMotion(chapters[nextIndex], "swap")',
        ):
            with self.subTest(contract=contract):
                self.assertIn(contract, self.source)

        self.assertNotIn('window.scrollTo(', self.source)
        self.assertIn('const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;', self.source)

    def test_homepage_keeps_real_routes_and_non_diagnosis_language(self):
        for route in (
            'href="/book-appointment/"',
            'data-href="/treatments/acne-treatment/"',
            'data-href="/conditions/"',
            'href="/dr-cheena-langer/"',
        ):
            with self.subTest(route=route):
                self.assertIn(route, self.homepage)
        self.assertIn("it does not diagnose a condition", self.homepage)
        self.assertIn("not a diagnosis", self.homepage)
