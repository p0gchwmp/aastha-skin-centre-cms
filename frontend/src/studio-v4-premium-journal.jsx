import { useState } from 'react';
import { createRoot } from 'react-dom/client';
import { motion } from 'motion/react';

// Original journal adaptation of the React Bits Stepper navigation pattern.
function Sampler({ stories, canMove }) {
  const [position, setPosition] = useState(0);
  const [direction, setDirection] = useState(0);
  const story = stories[position];
  const turn = step => {
    setDirection(step);
    setPosition(Math.max(0, Math.min(stories.length - 1, position + step)));
  };
  return <div className="v12-sampler-panel">
    <nav aria-label="Article previews">
      <button type="button" disabled={position === 0} onClick={() => turn(-1)} aria-label="Previous article">←</button>
      <span role="status">{position + 1} / {stories.length}</span>
      <button type="button" disabled={position + 1 === stories.length} onClick={() => turn(1)} aria-label="Next article">→</button>
    </nav>
    <motion.div key={story.href} initial={canMove() && direction ? { x: 12 * direction } : false}
      animate={{ x: 0 }} transition={{ type: 'spring', stiffness: 320, damping: 30 }}>
      <h3><a href={story.href}>{story.title}</a></h3>
      <p>{story.intro}</p>
    </motion.div>
  </div>;
}

export function mountJournalSampler(details, canMove) {
  const stories = [...details.closest('[data-v4-journal-index]').querySelectorAll('[data-journal-story]')]
    .map(article => {
      const link = article.querySelector('h2 a, h3 a');
      return { href: link.href, title: link.textContent.trim(), intro: article.querySelector('h2 + p, h3 + p')?.textContent.trim() };
    });
  if (!stories.length) return () => {};
  const root = createRoot(details.querySelector('[data-v12-journal-island]'));
  const fallback = details.querySelector('[data-v12-journal-fallback]');
  root.render(<Sampler stories={stories} canMove={canMove} />);
  fallback.hidden = true;
  return () => { root.unmount(); fallback.hidden = false; };
}
