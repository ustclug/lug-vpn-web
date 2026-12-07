import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree

from werkzeug.exceptions import NotFound


class DocumentLinkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from app import app, documents
        except ModuleNotFoundError as exc:
            raise unittest.SkipTest('application dependencies are unavailable') from exc
        cls.app = app
        cls.documents = documents

    def test_only_relative_markdown_links_open_as_local_guides(self):
        links = {
            'relative': 'stargazing.md',
            'external': 'https://observatory.example/guides/stargazing.md',
            'protocol-relative': '//observatory.example/guides/stargazing.md',
            'download': '/static/star-chart.pdf',
        }
        with TemporaryDirectory() as directory, self.app.test_request_context('/'):
            root = Path(directory)
            (root / 'guides').mkdir()
            (root / 'guides/handbook.md').write_text('\n'.join(
                f'- [{label}]({href})' for label, href in links.items()
            ))
            with patch.object(self.documents, 'DOC_ROOT_PATH', root):
                html = self.documents.render_markdown_file('guides/handbook.md', standalone=True)
        anchors = {a.text: a.attrib for a in ElementTree.fromstring(html).iter('a')}
        self.assertEqual(anchors['relative']['href'], '/docs/guides/stargazing.md')
        self.assertEqual(anchors['relative']['target'], '_blank')
        for label in ('external', 'protocol-relative', 'download'):
            self.assertEqual(anchors[label], {'href': links[label]})

    def test_linked_file_must_resolve_to_markdown_inside_the_mount(self):
        with TemporaryDirectory() as directory, self.app.test_request_context('/'):
            root = Path(directory) / 'doc'
            root.mkdir()
            outside = Path(directory) / 'outside.md'
            outside.write_text('Outside')
            (root / 'outside-link.md').symlink_to(outside)
            (root / 'notes.txt').write_text('Notes')
            (root / 'notes.md').symlink_to(root / 'notes.txt')
            with patch.object(self.documents, 'DOC_ROOT_PATH', root):
                for filename in ('outside-link.md', 'notes.md', '../outside.md', 'missing.md'):
                    with self.subTest(filename=filename), self.assertRaises(NotFound):
                        self.documents.render_markdown_file(filename, standalone=True)
