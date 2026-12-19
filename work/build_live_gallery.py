"""Generate the branch-hosted Canary live visualization gallery.

The committed page queries GitHub's public API at runtime, so it does not copy
or duplicate visualization files. Output is deliberately restricted to the
repository's ``docs`` directory.
"""

from __future__ import annotations

import argparse
from pathlib import Path


GALLERY_HTML = r'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light">
  <title>Canary live visualization gallery</title>
  <style>
    :root {
      --ink: #142f35;
      --muted: #607276;
      --paper: #f4f1e9;
      --panel: rgba(255, 255, 255, .84);
      --line: rgba(20, 47, 53, .15);
      --orange: #e9792f;
      --teal: #147f7a;
      --shadow: 0 20px 55px rgba(31, 51, 55, .12);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0; min-height: 100vh; color: var(--ink);
      background:
        radial-gradient(circle at 8% 0%, rgba(255, 213, 31, .42), transparent 28rem),
        radial-gradient(circle at 100% 16%, rgba(20, 127, 122, .15), transparent 34rem),
        var(--paper);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    header, main { width: min(1500px, calc(100% - 36px)); margin-inline: auto; }
    header { padding: 54px 0 30px; }
    .live {
      display: inline-flex; align-items: center; gap: 8px; padding: 8px 12px;
      border: 1px solid rgba(20, 127, 122, .32); border-radius: 999px;
      color: #0b625e; background: rgba(255,255,255,.72); font-size: 13px;
      font-weight: 750; letter-spacing: .04em; text-transform: uppercase;
    }
    .live::before {
      content: ""; width: 9px; height: 9px; border-radius: 50%; background: #22a474;
      box-shadow: 0 0 0 5px rgba(34,164,116,.13);
    }
    h1 {
      max-width: 900px; margin: 22px 0 10px; font-size: clamp(42px, 7vw, 82px);
      line-height: .96; letter-spacing: -.055em;
    }
    .lede { max-width: 800px; margin: 0; color: var(--muted); font-size: clamp(17px, 2vw, 21px); line-height: 1.55; }
    .toolbar {
      display: grid; grid-template-columns: minmax(240px, 1fr) auto; gap: 12px;
      margin-top: 28px; padding: 12px; border: 1px solid var(--line); border-radius: 18px;
      background: var(--panel); box-shadow: var(--shadow); backdrop-filter: blur(14px);
    }
    input {
      width: 100%; border: 1px solid var(--line); border-radius: 12px; padding: 13px 15px;
      color: var(--ink); background: white; font: inherit;
    }
    button {
      min-height: 46px; border: 0; border-radius: 12px; padding: 0 18px;
      color: white; background: var(--ink); font: inherit; font-weight: 700; cursor: pointer;
    }
    button:hover { background: var(--teal); }
    button:disabled { cursor: wait; opacity: .6; }
    .status {
      display: flex; gap: 12px; flex-wrap: wrap; margin: 13px 3px 0;
      color: var(--muted); font-size: 13px;
    }
    .status a { color: var(--teal); text-decoration: none; font-weight: 700; }
    .status code { color: var(--ink); overflow-wrap: anywhere; }
    .error { color: #a13c32; font-weight: 700; }
    main { padding: 14px 0 70px; }
    .gallery-group { margin-top: 52px; }
    .section-heading {
      display: flex; align-items: end; justify-content: space-between; gap: 24px; margin-bottom: 17px;
    }
    .eyebrow { margin: 0 0 5px; color: var(--orange); font-size: 12px; font-weight: 850; letter-spacing: .12em; text-transform: uppercase; }
    h2 { margin: 0; font-size: clamp(22px, 3vw, 34px); letter-spacing: -.035em; }
    .count { color: var(--muted); font-size: 14px; white-space: nowrap; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 310px), 1fr)); gap: 18px; }
    .card {
      overflow: hidden; border: 1px solid var(--line); border-radius: 18px;
      background: rgba(255,255,255,.85); box-shadow: 0 10px 30px rgba(31,51,55,.08);
      transition: transform .18s ease, box-shadow .18s ease;
    }
    .card:hover { transform: translateY(-3px); box-shadow: 0 18px 40px rgba(31,51,55,.14); }
    .preview {
      display: grid; place-items: center; aspect-ratio: 16 / 10; padding: 12px;
      background: linear-gradient(145deg, #e9e5db, #fbfaf6);
    }
    .preview img { display: block; width: 100%; height: 100%; object-fit: contain; border-radius: 9px; }
    .card-copy { padding: 16px 17px 18px; }
    h3 { margin: 0 0 8px; font-size: 18px; letter-spacing: -.02em; }
    .path { margin: 0; color: var(--muted); font: 12px/1.45 ui-monospace, SFMono-Regular, Consolas, monospace; overflow-wrap: anywhere; }
    .empty {
      grid-column: 1 / -1; padding: 28px; border: 1px dashed rgba(20,47,53,.25);
      border-radius: 16px; color: var(--muted); background: rgba(255,255,255,.45);
    }
    .hidden { display: none !important; }
    footer { padding: 28px 18px 46px; text-align: center; color: var(--muted); font-size: 13px; }
    @media (max-width: 640px) {
      header, main { width: min(100% - 22px, 1500px); }
      header { padding-top: 32px; }
      .toolbar { grid-template-columns: 1fr; }
      .section-heading { align-items: start; flex-direction: column; gap: 7px; }
    }
  </style>
</head>
<body>
  <header>
    <span class="live">Tracking public main</span>
    <h1>Canary, in view.</h1>
    <p class="lede">One shared gallery for Ian, Eva, and their agents. It reads visualization paths directly from the public repository and updates the cards in place after a push to <strong>main</strong>.</p>
    <div class="toolbar">
      <input id="filter" type="search" placeholder="Filter by image name or path" aria-label="Filter gallery">
      <button id="refresh" type="button">Check now</button>
    </div>
    <div class="status">
      <span id="sync">Loading the current main tree…</span>
      <span>Commit <a id="commit-link" href="https://github.com/hyperion-code/canary-servo-bird/commits/main"><code id="commit-sha">loading</code></a></span>
      <span id="rate"></span>
    </div>
  </header>
  <main id="gallery"></main>
  <footer id="footer">Visualizations remain canonical in Git; this page stores no image copies.</footer>
  <script>
    'use strict';

    const repository = 'hyperion-code/canary-servo-bird';
    const branch = 'main';
    const pollIntervalMs = 90000;
    const imagePattern = /\.(?:gif|jpe?g|png|svg|webp)$/i;
    const supersededPrefixes = [
      'outputs/concepts/pivot-',
      'outputs/concepts/integrated-'
    ];
    const groups = [
      { key: 'canonical', label: 'Canonical outputs', description: 'Reviewed geometry renders and release visuals', prefix: 'outputs/' },
      { key: 'ian', label: 'Ian lane', description: "Visual handoffs contributed through Ian's lane", prefix: 'collaboration/ian/' },
      { key: 'eva', label: 'Eva lane', description: "Visual handoffs contributed through Eva's lane", prefix: 'collaboration/eva/' }
    ];

    const gallery = document.getElementById('gallery');
    const sync = document.getElementById('sync');
    const rate = document.getElementById('rate');
    const commitSha = document.getElementById('commit-sha');
    const commitLink = document.getElementById('commit-link');
    const refreshButton = document.getElementById('refresh');
    const filterInput = document.getElementById('filter');
    const footer = document.getElementById('footer');
    let liveCommit = '';
    let pollTimer = 0;
    let refreshInFlight = false;

    function encodePath(path) {
      return path.split('/').map(encodeURIComponent).join('/');
    }

    function titleFor(path) {
      const filename = path.split('/').pop().replace(/\.[^.]+$/, '');
      return filename.replace(/[-_]+/g, ' ').replace(/\b\w/g, (character) => character.toUpperCase());
    }

    function groupFor(path) {
      return groups.find((group) => path.startsWith(group.prefix));
    }

    function isSuperseded(path) {
      return supersededPrefixes.some((prefix) => path.startsWith(prefix));
    }

    function makeCard(path, rawUrl) {
      const card = document.createElement('article');
      card.className = 'card';
      const title = titleFor(path);
      card.dataset.search = `${title} ${path}`.toLowerCase();

      const preview = document.createElement('a');
      preview.className = 'preview';
      preview.href = rawUrl;
      preview.target = '_blank';
      preview.rel = 'noopener';

      const image = document.createElement('img');
      image.src = rawUrl;
      image.alt = title;
      image.loading = 'lazy';
      image.decoding = 'async';
      preview.append(image);

      const copy = document.createElement('div');
      copy.className = 'card-copy';
      const heading = document.createElement('h3');
      heading.textContent = title;
      const pathLabel = document.createElement('p');
      pathLabel.className = 'path';
      pathLabel.textContent = path;
      copy.append(heading, pathLabel);
      card.append(preview, copy);
      return card;
    }

    function emptyState(group) {
      const empty = document.createElement('div');
      empty.className = 'empty';
      empty.textContent = `No visualization images have been pushed to ${group.label} yet.`;
      return empty;
    }

    function render(records, commit, tree, truncated) {
      const fragment = document.createDocumentFragment();
      for (const group of groups) {
        const paths = records.filter((path) => groupFor(path)?.key === group.key);
        const section = document.createElement('section');
        section.className = 'gallery-group';
        const sectionHeading = document.createElement('div');
        sectionHeading.className = 'section-heading';
        const headingCopy = document.createElement('div');
        const eyebrow = document.createElement('p');
        eyebrow.className = 'eyebrow';
        eyebrow.textContent = group.label;
        const heading = document.createElement('h2');
        heading.textContent = group.description;
        headingCopy.append(eyebrow, heading);
        const count = document.createElement('span');
        count.className = 'count';
        count.textContent = `${paths.length} image${paths.length === 1 ? '' : 's'}`;
        sectionHeading.append(headingCopy, count);

        const grid = document.createElement('div');
        grid.className = 'grid';
        if (paths.length === 0) {
          grid.append(emptyState(group));
        } else {
          for (const path of paths) {
            const rawUrl = `https://raw.githubusercontent.com/${repository}/${commit}/${encodePath(path)}?tree=${tree}`;
            grid.append(makeCard(path, rawUrl));
          }
        }
        section.append(sectionHeading, grid);
        fragment.append(section);
      }
      gallery.replaceChildren(fragment);
      commitSha.textContent = commit;
      commitLink.href = `https://github.com/${repository}/commit/${commit}`;
      const qualifier = truncated ? ' GitHub marked the recursive tree response as truncated.' : '';
      footer.textContent = `${records.length} visualization image${records.length === 1 ? '' : 's'} at ${commit.slice(0, 10)}.${qualifier}`;
      applyFilter();
    }

    function applyFilter() {
      const query = filterInput.value.trim().toLowerCase();
      document.querySelectorAll('.card').forEach((card) => {
        card.classList.toggle('hidden', Boolean(query) && !card.dataset.search.includes(query));
      });
      document.querySelectorAll('.gallery-group').forEach((section) => {
        const cards = [...section.querySelectorAll('.card')];
        section.classList.toggle('hidden', cards.length > 0 && cards.every((card) => card.classList.contains('hidden')));
      });
    }

    async function fetchJson(url) {
      const response = await fetch(url, { cache: 'no-store' });
      const remaining = response.headers.get('x-ratelimit-remaining');
      const reset = response.headers.get('x-ratelimit-reset');
      if (remaining !== null) rate.textContent = `Public API requests remaining: ${remaining}`;
      if (!response.ok) {
        const resetMessage = reset ? `; resets ${new Date(Number(reset) * 1000).toLocaleTimeString()}` : '';
        throw new Error(`GitHub API ${response.status}${resetMessage}`);
      }
      return response.json();
    }

    function scheduleNext() {
      window.clearTimeout(pollTimer);
      pollTimer = window.setTimeout(() => refresh(false), pollIntervalMs);
    }

    async function refresh(manual) {
      if (refreshInFlight) return;
      refreshInFlight = true;
      refreshButton.disabled = true;
      sync.classList.remove('error');
      sync.textContent = manual ? 'Checking main now…' : 'Checking main for a newer commit…';
      try {
        // One public tree request every 90 seconds stays below GitHub's
        // unauthenticated 60-request/hour limit, before manual refreshes.
        const tree = await fetchJson(`https://api.github.com/repos/${repository}/git/trees/${branch}?recursive=1&cache=${Date.now()}`);
        if (tree.sha !== liveCommit) {
          const records = tree.tree
            .filter((entry) => (
              entry.type === 'blob'
              && imagePattern.test(entry.path)
              && groupFor(entry.path)
              && !isSuperseded(entry.path)
            ))
            .map((entry) => entry.path)
            .sort((left, right) => left.localeCompare(right, undefined, { sensitivity: 'base' }));
          render(records, tree.sha, tree.sha, Boolean(tree.truncated));
          liveCommit = tree.sha;
          sync.textContent = `Updated in place to ${liveCommit.slice(0, 10)}. Next automatic check in 90 seconds.`;
        } else {
          sync.textContent = `Live at ${liveCommit.slice(0, 10)}. Next automatic check in 90 seconds.`;
        }
      } catch (error) {
        sync.classList.add('error');
        sync.textContent = `${error.message}. The current cards remain visible; retrying in 90 seconds.`;
      } finally {
        refreshInFlight = false;
        refreshButton.disabled = false;
        scheduleNext();
      }
    }

    filterInput.addEventListener('input', applyFilter);
    refreshButton.addEventListener('click', () => {
      window.clearTimeout(pollTimer);
      refresh(true);
    });
    refresh(false);
  </script>
</body>
</html>
'''


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="repository root (defaults to the parent of work/)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="output HTML; defaults to <root>/docs/index.html and must stay under <root>/docs",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = args.root.resolve()
    docs = (root / "docs").resolve()
    target = (args.output or (docs / "index.html")).resolve()
    try:
        target.relative_to(docs)
    except ValueError as error:
        raise ValueError(f"gallery output must stay inside {docs}: {target}") from error
    if target == docs:
        raise ValueError("gallery output must be a file, not the docs directory")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(GALLERY_HTML, encoding="utf-8", newline="\n")
    print(f"wrote branch-hosted live gallery to {target}")


if __name__ == "__main__":
    main()
