export function mountJournal(index) {
  const filter = index.querySelector('[data-v4-journal-find]');
  if (!filter) return;

  const input = filter.querySelector('input');
  const count = filter.querySelector('[data-v4-journal-count]');
  const empty = index.querySelector('[data-v4-journal-empty]');
  const stories = [...index.querySelectorAll('[data-journal-story]')].map(story => [
    story, [...story.querySelectorAll('h2, h3, p:not(.v4-editorial-label)')]
      .map(node => node.textContent.toLocaleLowerCase()).join(' '),
  ]);

  function update() {
    const terms = input.value.trim().toLocaleLowerCase().split(/\s+/);
    let shown = 0;
    for (const [story, text] of stories) {
      const matches = terms.every(term => text.includes(term));
      story.hidden = !matches;
      if (matches) shown += 1;
    }
    count.textContent = `${shown} of ${stories.length} articles`;
    empty.hidden = shown !== 0;
  }

  input.addEventListener('input', update);
  update();
  filter.hidden = false;
}
