"""Recognize license identifiers in installed distribution metadata."""
import logging
import re
from importlib.metadata import Distribution
from pathlib import Path

from packaging.licenses import InvalidLicenseExpression, canonicalize_license_expression

# Known SPDX license names treated as standard for pass conditions.
STANDARD_LICENSES = {
    "mit",
    "mit license",
    "mit-cmu",
    "mit-0",
    "bsl-1.0",
    "apache-2.0",
    "apache license",
    "apache license 2.0",
    "apache license version 2.0",
    "apache 2",
    "apache 2.0",
    "apache license, version 2.0",
    "apache software license",
    "apache software license / bsd license",
    "apache software license / mit license",
    "bsd",
    "bsd license",
    "bsd-2-clause",
    "bsd-3-clause",
    "bsd 2-clause",
    "bsd 3-clause",
    "bsd 2-clause license",
    "bsd 3-clause license",
    "bsd-3-clause license",
    "3-clause bsd license",
    "python software foundation license",
    "python-2.0",
    "psf-2.0",
    "psfl",
    "cnri-python",
    "gpl",
    "gnu general public license",
    "lgpl",
    "lgpl-2.1",
    "lgplv3",
    "bsd, public domain",
    "bsd-3",
    "unlicense",
    "lgpl-2.0-only",
    "lgpl-2.0-or-later",
    "lgpl-2.1-only",
    "lgpl-2.1-or-later",
    "lgpl-3.0-only",
    "lgpl-3.0-or-later",
    "lgpl with exceptions",
    "gnu lesser general public license",
    "gnu library or lesser general public license (lgpl)",
    "mpl",
    "mozilla public license",
    "mozilla public license 2.0 (mpl 2.0)",
    "mpl-2.0",
    "isc license",
    "isc license (iscl)",
    "isc",
    "expat license",
    "dual license",
    # SPDX compound expressions common in transitive dependencies
    "mit and python-2.0",
    "mit or apache-2.0",
}

LICENSE_PATTERNS = [
    "MIT License",
    "Apache License",
    "BSD",
    "Python Software Foundation License",
    "GNU General Public License",
    "GNU Lesser General Public License",
    "Mozilla Public License",
    "ISC License",
]


def _standard_license(license: str) -> bool:
    """Recognize expressions made entirely of approved SPDX license IDs."""
    if license.lower() in STANDARD_LICENSES:
        return True
    try:
        expression = canonicalize_license_expression(
            re.sub(r"\bBSD 3-Clause\b", "BSD-3-Clause", license, flags=re.IGNORECASE)
        )
    except InvalidLicenseExpression:
        return False
    identifiers = re.findall(r"[^\s()]+", expression.lower())
    return all(
        token in STANDARD_LICENSES
        or token in {"and", "or", "with", "llvm-exception"}
        for token in identifiers
    )


def _license_from_dist(dist: Distribution) -> str:
    meta = dist.metadata
    # PEP 639 metadata uses License-Expression in place of the legacy License
    # field and license classifiers. Prefer the machine-readable SPDX value.
    license_str = meta.get("License-Expression", "").strip()
    if not license_str:
        license_str = meta.get("License", "").strip()
    if license_str.lower() == "apache 2":
        license_str = "Apache-2.0"
    if license_str and ("\n" in license_str or len(license_str) > 100):
        for pattern in LICENSE_PATTERNS:
            if pattern.lower() in license_str.lower():
                license_str = pattern
                break
        else:
            # Full legal text is not a license identifier. Use the package's
            # license classifiers/files rather than failing on the entire text.
            license_str = ""
    if not license_str or license_str == "UNKNOWN":
        classifiers = [
            c
            for c in meta.get_all("Classifier", [])
            if c.startswith("License ::")
        ]
        if classifiers:
            license_str = " / ".join(
                c.split("::")[-1].strip() for c in classifiers
            )
    if not license_str or license_str == "UNKNOWN":
        for file in dist.files or []:
            name = file.name.upper()
            if "LICENSE" in name or "COPYING" in name:
                try:
                    text = Path(file.locate()).read_text(encoding="utf-8")
                except (OSError, UnicodeError) as error:
                    logging.getLogger(__name__).debug("Cannot read license file %s: %s", file, error)
                    continue
                for pattern in LICENSE_PATTERNS:
                    if pattern.lower() in text.lower():
                        license_str = pattern
                        break
            if license_str and license_str != "UNKNOWN":
                break
    return license_str or "UNKNOWN"


