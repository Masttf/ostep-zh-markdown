/* Run after Quarto render: verify the adapter against Quarto's actual engine. */
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { test } = require('node:test');
const { JSDOM } = require('jsdom');
const site = path.join(__dirname, '../build/_site');

test('generated search keeps exact section numbers first, finds Chinese terms, and excludes guide/PDF', async () => {
  const Fuse = require(path.join(site, 'site_libs/quarto-search/fuse.min.js'));
  const docs = JSON.parse(fs.readFileSync(path.join(site, 'search.json'), 'utf8'));
  const index = new Fuse(docs, {
    keys: [{ name: 'title', weight: 20 }, { name: 'section', weight: 20 }, { name: 'text', weight: 10 }],
    ignoreLocation: true, threshold: 0.1
  });
  const dom = new JSDOM('<main class="content"></main>', {
    url: 'https://example.test/ostep-zh-markdown/', runScripts: 'outside-only'
  });
  try {
    dom.window.Fuse = Fuse;
    dom.window.eval(fs.readFileSync(path.join(site, 'site_libs/quarto-search/quarto-search.js'), 'utf8'));
    assert.equal(typeof dom.window.fuseSearch, 'function', 'Review reader.js adapter when upgrading Quarto');
    dom.window.eval(fs.readFileSync(path.join(site, 'reader.js'), 'utf8'));
    const queries = [
      ['4.2', 'chapter-04.html'],
      ['进程', 'chapter-04.html'],
      ['分页', 'chapter-18.html'],
      ['信号量', 'chapter-31.html'],
      ['日志结构文件系统', 'chapter-43.html']
    ];
    for (const [query, expected] of queries) {
      const hits = await dom.window.fuseSearch(query, index, { limit: 20 });
      assert.ok(hits.some(hit => hit.href.includes(expected)), query);
      if (query === '4.2') {
        assert.ok(
          hits[0].href.startsWith(expected),
          `Exact section must come first, got: ${JSON.stringify(hits.slice(0, 3))}`
        );
      }
    }
    assert.ok(!docs.some(doc => /(?:^|\/)guide\.html(?:#|$)/.test(doc.href)), 'Guide page should be excluded from search');
    assert.ok(!docs.some(doc => /\.pdf(?:#|$)/i.test(doc.href)), 'PDF links must not appear in search index');
  } finally {
    dom.window.close();
  }
});
