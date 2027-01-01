"""MkDocs build hooks for the Nubenetes V2 portal.

Auto-versions cache-busted static assets so a CSS/JS change never goes stale
behind a hand-maintained `?v=` query string again (see v2.9.45 regression where
the Trending "Show more" disclosure was invisible to returning visitors because
`?v=` was pinned to 2.9.42).

The version is resolved from, in order:
  1. $SITE_VERSION  (set explicitly by the deploy workflow)
  2. the latest git tag (`git describe --tags --abbrev=0`)
If neither is available (e.g. a local `mkdocs serve` in a shallow checkout),
the asset URLs are left untouched so the build never fails.
"""
import hashlib
import logging
import os
import shutil
import subprocess
try:
    from mkdocs.plugins import event_priority
except ImportError:
    def event_priority(_priority):
        def _decorator(fn):
            return fn
        return _decorator

log = logging.getLogger("mkdocs.hooks")

# Static assets whose URL should carry the release version as a cache-buster.
_VERSIONED_ASSETS = ("extra.css", "v2_elite.css", "v2_filter.js", "v2_explore.js", "ai_atlas.js", "v2_advisor.js", "extra.js")


def _resolve_version():
    v = os.environ.get("SITE_VERSION", "").strip()
    if not v:
        try:
            v = subprocess.check_output(
                ["git", "describe", "--tags", "--abbrev=0"],
                stderr=subprocess.DEVNULL,
            ).decode().strip()
        except Exception:
            return None
    return v.lstrip("v") or None


def _asset_content_hash(docs_dir, clean_path):
    if not docs_dir or not clean_path:
        return None
    candidate = os.path.join(docs_dir, clean_path.lstrip("/"))
    if not os.path.isfile(candidate):
        return None
    try:
        with open(candidate, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()[:8]
    except Exception:
        return None


def _bump(items, version, docs_dir=None):
    out = []
    for item in items:
        # extra_javascript entries may be plain strings or ExtraScript objects.
        path = item if isinstance(item, str) else getattr(item, "path", None)
        if path and any(name in path for name in _VERSIONED_ASSETS):
            clean_path = path.split("?")[0]
            digest = _asset_content_hash(docs_dir, clean_path)
            if version and digest:
                token = f"{version}-{digest}"
            else:
                token = digest or version
            new_path = f"{clean_path}?v={token}" if token else clean_path
            if isinstance(item, str):
                out.append(new_path)
            else:
                item.path = new_path
                out.append(item)
        else:
            out.append(item)
    return out


def on_config(config, **kwargs):
    version = _resolve_version()
    docs_dir = config.get("docs_dir")
    config["extra_css"] = _bump(config.get("extra_css", []), version, docs_dir=docs_dir)
    config["extra_javascript"] = _bump(config.get("extra_javascript", []), version, docs_dir=docs_dir)
    return config


@event_priority(40)
def on_env(env, *, config, files, **kwargs):
    """Guard against mkdocs-material PrivacyPlugin FileNotFoundError on transient network timeouts.

    PrivacyPlugin.on_env (priority 50) appends queued external assets to ``files``
    without verifying that ``_fetch()`` succeeded and wrote ``file.abs_src_path``
    to ``.cache/plugin/privacy``. If any external download times out (5s limit),
    ``files.copy_static_files()`` crashes the build with ``FileNotFoundError``.
    Running at priority 40 prunes any missing privacy-cache files before copy.
    """
    missing = [
        f for f in list(files)
        if getattr(f, "abs_src_path", None)
        and ".cache/plugin/privacy" in str(f.abs_src_path).replace("\\", "/")
        and not os.path.exists(f.abs_src_path)
    ]
    for f in missing:
        log.warning(
            "Pruning missing privacy-cached external asset (download timed out): %s",
            f.src_uri,
        )
        files.remove(f)
    return env


def on_post_build(config, **kwargs):
    """Copy dot-directories (e.g. .well-known) and minify versioned CSS/JS in-place.

    ``mkdocs-minify-plugin`` renames outputs to ``.min.css`` / ``.min.js`` and
    fails to match our ``?v=<version>-<sha256[:8]>`` URLs emitted by
    ``on_config``. Minifying directly inside ``site_dir`` keeps exact filenames
    and cache-busting hashes intact.
    """
    site_dir = config.get("site_dir") if config else None
    if not site_dir or not os.path.isdir(site_dir):
        return

    docs_dir = config.get("docs_dir") if config else None
    if docs_dir:
        src_wk = os.path.join(docs_dir, ".well-known")
        if os.path.isdir(src_wk):
            try:
                shutil.copytree(src_wk, os.path.join(site_dir, ".well-known"), dirs_exist_ok=True)
            except Exception as exc:
                log.warning("Failed to copy .well-known directory: %s", exc)

    css_targets = ("static/extra.css", "static/v2_elite.css")
    js_targets = ("static/v2_filter.js", "static/v2_explore.js", "static/ai_atlas.js", "static/v2_advisor.js", "javascript/extra.js")

    try:
        import csscompressor
    except Exception as exc:
        log.warning("csscompressor unavailable; skipping CSS minification: %s", exc)
        csscompressor = None

    try:
        import jsmin as _jsmin
    except Exception as exc:
        log.warning("jsmin unavailable; skipping JS minification: %s", exc)
        _jsmin = None

    if csscompressor is not None:
        for rel in css_targets:
            full = os.path.join(site_dir, rel)
            if not os.path.isfile(full):
                continue
            try:
                with open(full, "r", encoding="utf-8") as fh:
                    src = fh.read()
                minified = csscompressor.compress(src)
                if minified and len(minified) < len(src):
                    with open(full, "w", encoding="utf-8") as fh:
                        fh.write(minified)
                    log.info(
                        "Minified CSS %s: %d -> %d bytes (saved %d bytes)",
                        rel, len(src), len(minified), len(src) - len(minified),
                    )
            except Exception as exc:
                log.warning("Failed to minify CSS %s: %s", rel, exc)

    if _jsmin is not None:
        for rel in js_targets:
            full = os.path.join(site_dir, rel)
            if not os.path.isfile(full):
                continue
            try:
                with open(full, "r", encoding="utf-8") as fh:
                    src = fh.read()
                # Preserve ES6 template literals enclosed in backticks.
                minified = _jsmin.jsmin(src, quote_chars="'\"`")
                if minified and len(minified) < len(src):
                    with open(full, "w", encoding="utf-8") as fh:
                        fh.write(minified)
                    log.info(
                        "Minified JS %s: %d -> %d bytes (saved %d bytes)",
                        rel, len(src), len(minified), len(src) - len(minified),
                    )
            except Exception as exc:
                log.warning("Failed to minify JS %s: %s", rel, exc)
