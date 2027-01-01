"""Snapshot the real API into an existing Vite build for GitHub Pages."""

import argparse
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient  # noqa: E402

from backend.app import app  # noqa: E402
from backend.reference import CONTENT_VERSION, ROUTE_REDIRECTS, ReferenceSite  # noqa: E402
from backend.demo import CONTENT as DEMO_CONTENT, load_manifest


REDIRECT_LABELS = {
    '/demo': ('Vertebrae Study · Hongkang Chu', 'Open Vertebrae Study'),
    '/about': ('Hongkang Chu', 'Open homepage'),
    '/researches': ('Research · Hongkang Chu', 'Open Research'),
    '/publications': ('Publications · Hongkang Chu', 'Open Publications'),
    '/projects': ('Projects · Hongkang Chu', 'Open Projects'),
}


def redirect_html(route: str, target: str) -> str:
    base, _, fragment = target.partition('#')
    title, label = REDIRECT_LABELS.get(route, ('Hongkang Chu', 'Continue'))
    if fragment:
        hash_expr = f'(location.hash||{json.dumps("#" + fragment)})'
    else:
        hash_expr = 'location.hash'
    return (
        '<!doctype html><html lang="en"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<link rel="canonical" href="https://chuhongkang.com{base}">'
        f'<meta http-equiv="refresh" content="0;url={target}">'
        f'<title>{title}</title>'
        f'<script>location.replace({json.dumps(base)}+location.search+{hash_expr})</script>'
        f'</head><body><a href="{target}">{label}</a></body></html>\n'
    )


def export_static(dist_dir: Path) -> Path:
    dist_dir = dist_dir.resolve()
    index = dist_dir / "index.html"
    if not index.is_file():
        raise FileNotFoundError(f"Vite build missing: {index}. Build the frontend first.")

    with TestClient(app) as client:
        response = client.get("/api/site.json")
        response.raise_for_status()
        payload = ReferenceSite.model_validate(response.json()).model_dump(mode="json")
        reference_response = client.get('/api/reference.json')
        reference_response.raise_for_status()
        reference = ReferenceSite.model_validate(reference_response.json()).model_dump(mode='json')

    endpoint_file = dist_dir / "api" / "site.json"
    endpoint_file.parent.mkdir(parents=True, exist_ok=True)
    endpoint_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (endpoint_file.parent / 'reference.json').write_text(json.dumps(reference, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (endpoint_file.parent / f'reference.{CONTENT_VERSION}.json').write_text(json.dumps(reference, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if DEMO_CONTENT.is_file():
        manifest = load_manifest()
        demo_dir = endpoint_file.parent / 'demo'
        demo_dir.mkdir(exist_ok=True)
        content = manifest.model_dump_json(indent=2)
        (demo_dir / 'vertebrae.json').write_text(content + '\n')
        (demo_dir / f'vertebrae.{manifest.version}.json').write_text(content + '\n')
    for route in reference['pages']:
        if route == '/':
            continue
        route_dir = dist_dir / route.strip('/')
        route_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(index, route_dir / 'index.html')
    for route, target in ROUTE_REDIRECTS.items():
        route_dir = dist_dir / route.strip('/')
        route_dir.mkdir(parents=True, exist_ok=True)
        (route_dir / 'index.html').write_text(redirect_html(route, target), encoding='utf-8')
    shutil.copyfile(index, dist_dir / "404.html")
    (dist_dir / ".nojekyll").touch()
    return endpoint_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=ROOT / "frontend" / "dist")
    args = parser.parse_args()
    endpoint = export_static(args.dist)
    print(f"Exported API snapshot and routes to {endpoint.parent.parent}")
