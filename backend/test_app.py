import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from fastapi.testclient import TestClient

from backend.app import app, create_app
from backend.reference import CONTENT_VERSION, REFERENCE, ROUTE_REDIRECTS, ReferenceSite
from scripts.export_static import export_static
from backend.demo import load_manifest


def elements(node):
    if node.kind == 'element':
        yield node
        for child in node.children:
            yield from elements(child)


class PortfolioTests(unittest.TestCase):
    def test_reference_contract_and_content(self):
        with TestClient(app) as client:
            response = client.get('/api/reference.json')
            self.assertEqual(response.status_code, 200)
            snapshot = ReferenceSite.model_validate(response.json())
            self.assertEqual(snapshot.name, 'Hongkang Chu')
            self.assertEqual(snapshot.institution, 'UCAS')
            self.assertEqual(snapshot.documents, {})
            self.assertIn('/', snapshot.pages)
            self.assertIn('/projects/embodied', snapshot.pages)
            self.assertIn('/projects/vertebrae', snapshot.pages)
            for removed in ('/about', '/researches', '/publications', '/projects', '/demo'):
                self.assertNotIn(removed, snapshot.pages)
                self.assertIn(removed, ROUTE_REDIRECTS)
            home_sections = [n.attrs.get('id') for n in elements(snapshot.pages['/']) if n.tag == 'section']
            self.assertEqual(
                home_sections,
                ['about', 'news', 'research', 'experience', 'education', 'publications', 'projects'],
            )
            self.assertFalse(any(n.tag == 'nav' for n in elements(snapshot.pages['/'])))

    def test_private_projects_link_to_repository_roots(self):
        repos = {
            'medworld-jepa': 'https://github.com/MVChem/cvpr_project',
            'videoaudience': 'https://github.com/MVChem/27cvpr',
        }
        nodes = list(elements(REFERENCE.pages['/']))
        area = next(n for n in nodes if n.attrs.get('id') == 'areas')
        for project, url in repos.items():
            with self.subTest(project=project):
                self.assertTrue(any(n.attrs.get('href') == url for n in elements(area)))
                card = next(n for n in nodes if n.attrs.get('id') == project)
                links = [n for n in elements(card) if n.tag == 'a']
                figure = next(n for n in links if 'data-zoom' in n.attrs)
                self.assertEqual(figure.attrs['data-link'], url)
                self.assertEqual(figure.attrs['data-link-label'], 'GitHub (private)')
                self.assertEqual([n.attrs['href'] for n in links if n != figure], [url, url])
                self.assertIn('GitHub (private)', [n.children[0].text for n in links if n != figure])
                self.assertFalse(any(n.attrs.get('href') == '/projects#' + project for n in nodes))
                for anchor in (n for n in nodes if n.attrs.get('href') == url):
                    self.assertEqual(anchor.attrs['target'], '_blank')
                    self.assertEqual(anchor.attrs['rel'], 'noopener noreferrer')

    def test_embodied_projects_and_experiment_assets(self):
        ids = {'ego2agent', 'so-arm101', 'supersensing', 'robot-typing'}
        home = list(elements(REFERENCE.pages['/']))
        details = list(elements(REFERENCE.pages['/projects/embodied']))
        anchors = {node.attrs.get('id') for node in details if node.tag == 'section'}
        self.assertEqual(anchors, ids)
        links = {node.attrs.get('href') for node in home if node.tag == 'a'}
        for name in ids:
            self.assertIn('/projects/embodied/#' + name, links)
        card_ids = {node.attrs.get('id') for node in home if node.tag == 'article' and 'card' in node.attrs.get('class', '')}
        self.assertEqual(card_ids, {'medworld-jepa', 'videoaudience', 'vertebrae-study', 'vidfm3d'} | ids)
        ego = next(n for n in home if n.attrs.get('id') == 'ego2agent')
        self.assertIn('Body Sense', next(n for n in elements(ego) if n.tag == 'h3').model_dump_json())
        cover = next(n for n in elements(ego) if n.tag == 'img')
        self.assertEqual(cover.attrs['src'], '/experiments/nave.webp')
        heading = next(n for n in details if n.attrs.get('id') == 'ego2agent-title')
        self.assertIn('Body Sense', heading.model_dump_json())
        self.assertEqual(sum(node.tag == 'video' for node in details), 7)
        self.assertTrue(any(n.attrs.get('id') == 'cathedral' for n in details))
        self.assertIn('/experiments/pickup.mp4', {n.attrs.get('src') for n in details})
        self.assertIn('/experiments/keyboard-hardware.mp4', {n.attrs.get('src') for n in details})
        for name in ('ismrm-2026', 'ijms-druggable-proteins'):
            paper = next(n for n in home if n.attrs.get('id') == name)
            self.assertIn('Accepted', paper.model_dump_json())
            self.assertNotIn('First author', paper.model_dump_json())
            self.assertNotIn('Power Pitch Oral', paper.model_dump_json())
            self.assertTrue(any(n.tag == 'details' for n in elements(paper)))
        replay = next(n for n in details if n.attrs.get('data-replay') == 'navigation')
        self.assertEqual(len(replay.children), 4)
        public = Path(__file__).resolve().parents[1] / 'frontend/public'
        for node in home + details:
            for attr in ('src', 'poster'):
                url = node.attrs.get(attr, '')
                if url.startswith('/experiments/'):
                    self.assertTrue((public / url.lstrip('/')).is_file(), url)
            if node.tag == 'video':
                self.assertIn('controls', node.attrs)
                self.assertNotIn('autoplay', node.attrs)

    def test_public_endpoints_share_personal_content(self):
        with TestClient(app) as client:
            self.assertEqual(client.get("/api/health").json(), {"status": "ok"})
            response = client.get("/api/site.json")
            self.assertEqual(response.status_code, 200)
            site = ReferenceSite.model_validate(response.json())
            self.assertEqual(site, REFERENCE)
            self.assertEqual(response.json(), client.get('/api/reference.json').json())
            self.assertEqual(response.json(), client.get(f'/api/reference.{CONTENT_VERSION}.json').json())
            self.assertEqual(client.get('/api/reference.unknown.json').status_code, 404)

    def test_public_content_excludes_private_work_and_reference_author(self):
        content = REFERENCE.model_dump_json().lower()
        for excluded in ('medworld-jepa.pdf', 'videoaudience.pdf', 'mvchem/27cvpr/', 'mvchem/cvpr_project/', 'tgdnyovybf', 'chen fang', 'chenfang', 'medxr',
                         'gazeagent', 'audioguard', 'nyulangone', 'nowmad', 'chenf3@'):
            self.assertNotIn(excluded, content)
        self.assertIn('/photos/chuhongkang-centered.png', REFERENCE.profile.model_dump_json())
        for reference in ('https://openreview.net/forum?id=cfmMp2xvbk', '2610.32258', 'MedCaseAgent', 'erYE1VciKv', '10.1016/j.mrl.2026.200272', '10.1021/acs.jpclett.5c03529',
                          'ISMRM 2026', '10.3390/ijms25084507'):
            self.assertIn(reference.lower(), content)

    def test_public_documents_and_attachments_respect_disclosure_scope(self):
        public = Path(__file__).resolve().parents[1] / 'frontend/public'
        for path in ('CV.pdf', 'resume.pdf', 'previews/cv-1.png', 'previews/cv-2.png', 'previews/resume-1.png'):
            self.assertFalse((public / path).exists())
        self.assertNotIn('/cv', REFERENCE.pages)
        self.assertNotIn('/CV.pdf', REFERENCE.profile.model_dump_json())
        self.assertFalse((public / 'downloads/MDLE-V8.pptx').exists())
        self.assertFalse((public / 'img/simg-8f5a877c.webp').exists())
        resumes = {
            '/resume/Hongkang_Chu_CV_ZH.pdf': ('Hongkang_Chu_CV_ZH.pdf', '中文简历 (PDF)'),
            '/resume/Hongkang_Chu_CV_EN.pdf': ('Hongkang_Chu_CV_EN.pdf', 'English CV (PDF)'),
        }
        resume_dir = public / 'resume'
        self.assertEqual({p.name for p in resume_dir.iterdir()}, {name for name, _ in resumes.values()})
        for url, (filename, label) in resumes.items():
            pdf = public / url.lstrip('/')
            self.assertTrue(pdf.is_file(), url)
            self.assertTrue(pdf.read_bytes().startswith(b'%PDF-'), url)
        for scope in (REFERENCE.pages['/'], REFERENCE.profile):
            anchors = {n.attrs.get('href'): n for n in elements(scope) if n.tag == 'a' and 'download' in n.attrs}
            for url, (filename, label) in resumes.items():
                self.assertIn(url, anchors)
                self.assertEqual(anchors[url].attrs['download'], filename)
                self.assertIn(label, anchors[url].model_dump_json())

    def test_export_matches_api_and_serves_direct_routes(self):
        with TemporaryDirectory() as temp:
            dist = Path(temp) / "dist"
            dist.mkdir()
            index = "<!doctype html><html><body>Portfolio</body></html>"
            (dist / "index.html").write_text(index, encoding="utf-8")
            (Path(temp) / "private.txt").write_text("private", encoding="utf-8")
            endpoint = export_static(dist)
            with TestClient(create_app(dist)) as client:
                self.assertEqual(json.loads(endpoint.read_text(encoding="utf-8")), client.get("/api/site.json").json())
                routes = ["/"]
                routes += [route + '/' for route in REFERENCE.pages if route != '/']
                for route in routes:
                    response = client.get(route)
                    self.assertEqual(response.status_code, 200, route)
                    self.assertEqual(response.text, index)
                for route, target in ROUTE_REDIRECTS.items():
                    base, sep, fragment = target.partition('#')
                    expected_location = base + '?from=old-link' + (sep + fragment if sep else '')
                    for suffix in ('', '/'):
                        response = client.get(route + suffix + '?from=old-link', follow_redirects=False)
                        self.assertEqual(response.status_code, 308, route)
                        self.assertEqual(response.headers['location'], expected_location)
                    redirect = (dist / route.strip('/') / 'index.html').read_text()
                    self.assertIn('location.replace(', redirect)
                    self.assertIn('location.search+', redirect)
                    if fragment:
                        self.assertIn(f'(location.hash||"#{fragment}")', redirect)
                    else:
                        self.assertIn('location.search+location.hash', redirect)
                    self.assertIn(f'href="{target}"', redirect)
                self.assertEqual(client.get("/api/missing").status_code, 404)
                for path in ('/cv', '/CV.pdf', '/resume.pdf', '/previews/cv-1.png'):
                    self.assertEqual(client.get(path).status_code, 404, path)
                self.assertEqual(client.get("/assets/missing.js").status_code, 404)
                self.assertEqual(client.get("/%2e%2e/private.txt").status_code, 404)
            self.assertEqual((dist / "404.html").read_text(), index)
            self.assertTrue((dist / ".nojekyll").is_file())
            self.assertEqual(
                {path.relative_to(dist).as_posix() for path in dist.rglob("*") if path.is_file()},
                {"index.html", "404.html", ".nojekyll", "api/site.json", "api/reference.json", f"api/reference.{CONTENT_VERSION}.json", "api/demo/vertebrae.json", f"api/demo/vertebrae.{load_manifest().version}.json"} | {f"{route.strip('/')}/index.html" for route in routes if route != "/"} | {f"{route.strip('/')}/index.html" for route in ROUTE_REDIRECTS},
            )
            self.assertEqual(json.loads((dist/'api/reference.json').read_text()), REFERENCE.model_dump(mode='json'))

    def test_missing_build_fails_before_export(self):
        with TemporaryDirectory() as temp:
            dist = Path(temp)
            with self.assertRaises(FileNotFoundError):
                export_static(dist)
            self.assertFalse((dist / "api").exists())

    def test_research_demo_retains_authentic_cases_and_changed_slices(self):
        with TestClient(app) as client:
            response = client.get('/api/demo/vertebrae.json')
            self.assertEqual(response.status_code, 200)
            manifest = response.json()
            self.assertEqual(client.get(f"/api/demo/vertebrae.{manifest['version']}.json").json(), manifest)
            self.assertEqual(client.get('/api/demo/vertebrae.unknown.json').status_code, 404)
        self.assertFalse(manifest['groundTruthAvailable'])
        self.assertEqual({case['id'] for case in manifest['cases']}, {'BDMAP_00000006','BDMAP_00000031'})
        for case in manifest['cases']:
            self.assertEqual(len(case['labels']), 24)
            self.assertEqual(case['added_voxels'], 0)
            for plane,frames in case['frames'].items():
                indices=[frame['index'] for frame in frames]
                self.assertEqual(indices, sorted(set(indices)))
                edited=[frame for frame in frames if frame['index']==case['change_indices'][plane]]
                self.assertEqual(len(edited), 1)
                self.assertGreater(edited[0]['changedPixels'], 0)


if __name__ == "__main__":
    unittest.main()
