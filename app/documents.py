from pathlib import Path
from urllib.parse import unquote

from flask import abort, render_template_string, url_for
from markdown import Markdown
from markdown.treeprocessors import Treeprocessor
from markupsafe import Markup

from app import app


DOC_ROOT_PATH = Path(app.root_path) / 'doc'


class DocumentLinks(Treeprocessor):
    def __init__(self, md, filename):
        super().__init__(md)
        self.directory = Path(filename).parent

    def run(self, root):
        for link in root.iter('a'):
            href, separator, fragment = link.get('href', '').partition('#')
            path = href.split('?', 1)[0]
            if not path.endswith('.md') or path.startswith('/') or ':' in path:
                continue
            filename = str(self.directory / unquote(path))
            local_url = url_for('view_document', filename=filename)
            link.set('href', local_url + separator + fragment)
            link.set('target', '_blank')
            link.set('rel', 'noopener')


def render_markdown_file(filename, *, usage_links=False, standalone=False, **context):
    try:
        relative_path = Path(filename)
        if relative_path.is_absolute():
            raise ValueError('absolute document path')
        path = (DOC_ROOT_PATH / relative_path).resolve()
        resolved = path.relative_to(DOC_ROOT_PATH.resolve())
        if standalone and (resolved.suffix != '.md' or any(p.startswith('.') for p in resolved.parts)):
            abort(404)
        source = path.read_text(encoding='utf-8')
    except (OSError, ValueError, RuntimeError) as exc:
        if standalone:
            abort(404)
        app.logger.warning('Unable to read document %s: %s', filename, exc)
        source = '*(missing)*'

    md = Markdown(extensions=['extra', 'sane_lists'])
    if usage_links or standalone:
        md.treeprocessors.register(DocumentLinks(md, filename), 'document_links', 5)
    return Markup(md.convert(render_template_string(source, **context)))


def render_document_set(config_key, **context):
    usage_links = config_key == 'USAGE_DOCUMENTS'
    return [
        (title, render_markdown_file(filename, usage_links=usage_links, **context))
        for title, filename in app.config[config_key]
    ]
