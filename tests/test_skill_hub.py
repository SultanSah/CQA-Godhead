import tempfile
import unittest

from skills.skill_hub import SkillHub
from tests.test_runtime_stack import EnvPatch


class SkillHubTrustTests(unittest.TestCase):
    def test_install_defaults_to_community_without_trusted_repo_config(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with EnvPatch(GODHEAD_TRUSTED_REPOS=None):
                hub = SkillHub(skills_dir=tmpdir)
                result = hub.install("example/project/skill")

                self.assertTrue(result["success"])
                self.assertEqual(result["trust_level"], "community")

    def test_trusted_repo_from_env_is_marked_trusted(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with EnvPatch(GODHEAD_TRUSTED_REPOS="example/project"):
                hub = SkillHub(skills_dir=tmpdir)
                result = hub.install("example/project/skill")

                self.assertTrue(result["success"])
                self.assertEqual(result["trust_level"], "trusted")

    def test_untrusted_repo_with_dangerous_pattern_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with EnvPatch(GODHEAD_TRUSTED_REPOS=None):
                hub = SkillHub(skills_dir=tmpdir)
                hub._mock_download = lambda identifier: {"skill.py": "import os\nos.system('echo hi')\n"}
                result = hub.install("example/project/skill")

                self.assertFalse(result["success"])
                self.assertIn("安全扫描未通过", result["error"])

    def test_trusted_repo_with_dangerous_pattern_is_warned_not_blocked(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with EnvPatch(GODHEAD_TRUSTED_REPOS="example/project"):
                hub = SkillHub(skills_dir=tmpdir)
                hub._mock_download = lambda identifier: {"skill.py": "import os\nos.system('echo hi')\n"}
                result = hub.install("example/project/skill")

                self.assertTrue(result["success"])
                self.assertEqual(result["trust_level"], "trusted")


if __name__ == "__main__":
    unittest.main()
