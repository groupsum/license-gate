"""Exercise the pinned release helper with its two-package loopback fixture."""

import hashlib
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch


def main(actions_path: Path) -> int:
    """Verify the promoted evidence and the publication bundle fail closed."""
    sys.path.insert(0, str(actions_path.resolve() / "tests"))
    import test_uv_distributions as fixture
    import uv_consumer_fixture as consumer

    assertions = unittest.TestCase()
    qualify = fixture.qualify_publication
    deliver = fixture.workspace.deliver
    post = consumer.Registry.do_POST
    requests: list[str] = []

    def record_post(handler: consumer.Registry) -> None:
        requests.append(handler.path)
        post(handler)

    def check_delivery(bundle: Path, source: str, registry: str, python: str) -> None:
        approval_path = bundle / "publication.json"
        approval_bytes = approval_path.read_bytes()
        try:
            approval_path.unlink()
            with assertions.assertRaises(FileNotFoundError):
                deliver(bundle, source, registry, python)
            assertions.assertEqual(requests, [])

            altered = json.loads(approval_bytes)
            files = altered["distributions"][0]["files"]
            filename = next(iter(files))
            files[filename] = hashlib.sha256(b"altered artifact").hexdigest()
            fixture.workspace.write_json(approval_path, altered)
            with assertions.assertRaisesRegex(ValueError, "hashes"):
                deliver(bundle, source, registry, python)
            assertions.assertEqual(requests, [])
            assertions.assertFalse((bundle / "delivery.json").exists())
        finally:
            approval_path.write_bytes(approval_bytes)

        print("Missing and altered publication bundles each produced zero upload requests.", flush=True)
        deliver(bundle, source, registry, python)
        assertions.assertEqual(requests, ["/legacy/", "/legacy/"])
        receipt = json.loads((bundle / "delivery.json").read_bytes())
        (delivered,) = receipt["members"]
        (approved,) = json.loads(approval_bytes)["distributions"]
        assertions.assertEqual(delivered["files"], approved["files"])
        assertions.assertEqual(
            sorted(Path(name).suffix for name in delivered["files"]), [".gz", ".whl"]
        )
        assertions.assertEqual(delivered["registry_install"], "passed")
        print("Exactly two uploads matched the promoted hashes. Clean registry install passed.", flush=True)

    def check_qualification(workspace, invoke, bundle, members, tasks) -> None:
        def check_release(*args):
            if args[0] != "release-check":
                return invoke(*args)
            evidence = Path(".ssot/evidence/qualification.json")
            original = evidence.read_bytes()
            try:
                evidence.unlink()
                assertions.assertNotEqual(
                    invoke(*args, check=False, diagnostic="FileNotFoundError"),
                    0,
                )
                assertions.assertFalse((Path(args[1]) / "publication.json").exists())

                altered = json.loads(original)
                del altered["publication"]
                evidence.write_bytes(json.dumps(altered, separators=(",", ":")).encode())
                assertions.assertNotEqual(
                    invoke(*args, check=False, diagnostic="Promotion evidence hash differs"),
                    0,
                )
                assertions.assertFalse((Path(args[1]) / "publication.json").exists())
                assertions.assertEqual(requests, [])
            finally:
                evidence.write_bytes(original)
            print("Missing and altered promoted evidence blocked release qualification.", flush=True)
            return invoke(*args)

        qualify(workspace, check_release, bundle, members, tasks)

    with (
        patch.object(fixture, "qualify_publication", side_effect=check_qualification),
        patch.object(fixture.workspace, "deliver", side_effect=check_delivery),
        patch.object(consumer.Registry, "do_POST", record_post),
    ):
        result = unittest.TextTestRunner(verbosity=2).run(
            fixture.WorkspaceQualification("test_one_then_two_members_and_installed_artifacts")
        )
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1])))
