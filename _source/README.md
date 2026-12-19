# Editing Benerot

Edit one template per page in `templates/`. Change the wording in
`translations/en.json`, `translations/es.json` and `translations/it.json`.
Keep the same keys in all three files. Text is escaped automatically.
Use plain text in JSON and keep links, formatting and images in HTML.

For example, `{{ home.hello }}` reads the `hello` entry in the `home` section.
Keep links to other translated pages relative to the current page.
Use paths starting with `/` for shared images, stylesheets and downloads.

Double-click `Generate.bat` in the site root to rebuild all pages.
Alternatively, run `python _source/generate.py` from the site root with
Python 3.9 or newer. No packages are required. Use `Generate.bat --check`
to see whether the generated pages match the sources without writing files.

English pages keep their original URLs. Spanish pages live in `es/` and
Italian pages in `it/`. The shared Steam redirect in `wishlist/` is hand-written.
Run a local HTTP server from the site root to preview the pages.
Changes to generated HTML will be replaced on the next build.

When adding a page, copy a similar template and give it a new filename.
If you rename or remove a template, review the old generated pages separately.
The generator never deletes files. Keep the sources and generated pages together
in version control. Generation does not stage, commit, or publish anything.
