"""Build and attest a new static artifact from committed source only."""

import argparse
from hashlib import sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
HELD_NAMES = {"clinical-results", "creative-lab", "creative-lab-glass"}
DERMA_DIR = "studio-v4-avatar"
CONTEXTUAL_DIR = "studio-v4-contextual"


def digest(path):
    with path.open("rb") as stream:
        from hashlib import file_digest
        return file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--static-root", type=Path, default=ROOT / "staticfiles")
    parser.add_argument("--include-derma-dew", action="store_true",
                        help="Build a distinct artifact including Derma Dew character assets.")
    parser.add_argument("--include-contextual-photos", action="store_true",
                        help="Include the 300 packaged contextual WebP renditions for staging/approved release.")
    parser.add_argument("--staging-bundle", action="store_true",
                        help="Shorthand for hosted staging: includes Derma Dew + contextual photography.")
    parser.add_argument("--staff-review-bundle", action="store_true",
                        help="Shorthand for ₹0 private staff review: staging bundle + pre-built sanitised disposable SQLite DB in var/staff-review/.")
    parser.add_argument("--skip-pip-install", action="store_true",
                        help="Skip pip install when running inside a pre-provisioned local virtualenv.")
    args = parser.parse_args()
    include_derma_dew = bool(args.include_derma_dew or args.staging_bundle or args.staff_review_bundle)
    include_contextual = bool(args.include_contextual_photos or args.staging_bundle or args.staff_review_bundle)
    build_disposable_db = bool(args.staff_review_bundle)
    output = args.static_root.absolute()
    identity = output.with_name(output.name + ".release.json")
    on_render = os.environ.get("RENDER", "").strip().lower() == "true"
    if output.exists() or output.is_symlink() or identity.exists() or identity.is_symlink():
        if on_render:
            if output.is_symlink() or output.is_file():
                output.unlink()
            elif output.is_dir():
                shutil.rmtree(output)
            if identity.exists() or identity.is_symlink():
                identity.unlink()
        else:
            parser.error("Choose a new static output path and preserve the existing artifact.")

    def git(*command):
        return subprocess.check_output(["git", *command], cwd=ROOT, text=True).strip()

    source = git("rev-parse", "HEAD")
    dirty = git("status", "--porcelain", "--untracked-files=no")
    if dirty:
        if on_render:
            print(f"Note: Render build cache touched tracked paths; building strictly from immutable git archive {source}:\n{dirty}", flush=True)
        else:
            parser.error(f"Commit tracked changes before building a source-attested artifact:\n{dirty}")

    python = sys.executable
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if npm is None:
        parser.error("npm is required to build the locked frontend dependencies.")
    # Only the artifact setup and asset commands inherit this environment.
    env = {
        key: value for key, value in os.environ.items()
        if key.upper() not in {
            "DATABASE_URL", "SECRET_KEY", "DJANGO_SETTINGS_MODULE", "MEDIA_ROOT",
            "PYTHONPATH", "AASTHA_STUDIO_V4", "AASTHA_STUDIO_V4_DERMA_DEW",
            "AASTHA_STUDIO_V4_CONTEXTUAL_PHOTOS", "AASTHA_STUDIO_V4_PREMIUM_MOTION",
        } and not key.upper().startswith(("DJANGO_SUPERUSER_", "PG"))
    }
    commands = []
    with TemporaryDirectory(prefix="aastha-artifact-") as workspace:
        directory = Path(workspace)
        archive = directory / "source.zip"
        git("archive", "--format=zip", f"--output={archive}", source)
        checkout = directory / "source"
        with ZipFile(archive) as bundle:
            bundle.extractall(checkout)
        collected = directory / "staticfiles"
        env.update(
            DJANGO_SETTINGS_MODULE="aastha_cms.settings.artifact",
            AASTHA_ARTIFACT_STATIC_ROOT=str(collected),
            AASTHA_ARTIFACT_INCLUDE_DERMA_DEW="1" if include_derma_dew else "0",
            AASTHA_ARTIFACT_INCLUDE_CONTEXTUAL_PHOTOS="1" if include_contextual else "0",
        )

        def run(executable, *parameters):
            display = [Path(executable).stem, *parameters]
            commands.append(display)
            print(">", " ".join(display), flush=True)
            subprocess.run([executable, *parameters], cwd=checkout, env=env, check=True)

        if not args.skip_pip_install:
            run(python, "-m", "pip", "install", "-r", "requirements.txt")
        run(python, "tools/build_visual_cue_assets.py")
        run(python, "tools/build_studio_v4_renditions.py", "--release")
        run(python, "tools/verify_exact_page_snapshots.py")
        run(npm, "--prefix", "frontend", "ci", "--no-audit", "--no-fund")
        run(npm, "--prefix", "frontend", "run", "build")
        for script in sorted((checkout / "home/static/js").glob("editorial-v37*.js")):
            run("node", "--check", script.relative_to(checkout).as_posix())
        run("node", "--check", "home/static/js/appointment-form-controller.js")
        run("node", "--check", "home/static/js/staff-review-tools.js")
        excluded = sorted(
            HELD_NAMES
            | (set() if include_derma_dew else {DERMA_DIR})
            | (set() if include_contextual else {CONTEXTUAL_DIR})
        )
        run(python, "manage.py", "collectstatic", "--no-input", "--verbosity", "0",
            *(f"--ignore={name}" for name in excluded))

        disposable_attestation = None
        if build_disposable_db:
            prebuilt_root = ROOT / "var/staff-review"
            if prebuilt_root.exists():
                shutil.rmtree(prebuilt_root)
            prebuilt_root.mkdir(parents=True, exist_ok=True)
            db_out = prebuilt_root / "disposable-staging.sqlite3"
            media_out = prebuilt_root / "media"
            att_out = prebuilt_root / "disposable-staging-db.attestation.json"
            db_env = dict(env)
            db_env.update(
                DJANGO_SETTINGS_MODULE="aastha_cms.settings.production",
                SECRET_KEY="build-time-disposable-db-only-not-used-at-runtime",
                AASTHA_DISPOSABLE_STAGING_DB="1",
                AASTHA_DISPOSABLE_DB_PATH=str(db_out),
                MEDIA_ROOT=str(media_out),
            )
            commands.append(["python", "manage.py", "prepare_disposable_staging_db"])
            print("> python manage.py prepare_disposable_staging_db", flush=True)
            subprocess.run(
                [python, "manage.py", "prepare_disposable_staging_db", "--attestation-output", str(att_out)],
                cwd=checkout,
                env=db_env,
                check=True,
            )
            disposable_attestation = json.loads(att_out.read_text(encoding="utf-8"))

        files = {}
        for path in sorted(collected.rglob("*")):
            if path.is_file():
                relative = path.relative_to(collected)
                if set(relative.parts) & set(excluded):
                    raise RuntimeError(f"Excluded file was collected: {relative}")
                files[relative.as_posix()] = digest(path)
        manifest = files["staticfiles.json"]
        record = {
            "sourceSha": source,
            "manifestSha256": manifest,
            "artifactSha256": sha256(json.dumps(files, sort_keys=True).encode()).hexdigest(),
            "files": files,
            "dermaDewIncluded": include_derma_dew,
            "contextualPhotosIncluded": include_contextual,
            "disposableStagingDbBuilt": build_disposable_db,
            "disposableStagingDbAttestation": disposable_attestation,
            "excludedStaticDirectories": excluded,
            "commands": commands,
            "python": sys.version.split()[0],
            "node": subprocess.check_output(["node", "--version"], text=True, env=env).strip(),
            "npm": subprocess.check_output([npm, "--version"], text=True, env=env).strip(),
            "runtimeDependencies": {
                package: version(package) for package in ("Django", "Wagtail", "Pillow", "whitenoise", "psycopg")
            },
            "frontendLockSha256": digest(checkout / "frontend/package-lock.json"),
        }
        # Reserve new destinations. Neither an old deployment nor caller files are overwritten.
        output.mkdir(parents=True, exist_ok=False)
        shutil.copytree(collected, output, dirs_exist_ok=True)
        with identity.open("x", encoding="utf-8") as stream:
            json.dump(record, stream, indent=2)
    print(f"Source {source}\nManifest {manifest}\nIntegrity record {identity}")


if __name__ == "__main__":
    main()
