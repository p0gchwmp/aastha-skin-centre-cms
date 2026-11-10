import React, { useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { motion, useReducedMotion } from 'motion/react';
import './visit-stepper.css';

// Original Aastha study of the React Bits Stepper interaction pattern.
// A single panel and a moving marker keep links and focus in predictable order.
const steps = [
  {
    label: 'Choose a branch',
    title: 'Where will you visit?',
    description: 'Pick the Jammu branch that is easier for you to reach. Check its address and directions.',
    links: [
      ['Karan Nagar / Amphalla', '/locations/karan-nagar/'],
      ['Paloura Chowk', '/locations/paloura/'],
    ],
  },
  {
    label: 'Check availability',
    title: 'Check with reception.',
    description: 'Confirm your preferred date, branch and doctor availability before travelling.',
    links: [['Contact reception', '/contact/']],
  },
  {
    label: 'Prepare a request',
    title: 'Prepare your message.',
    description: 'The clinic form prepares a WhatsApp message for you to review and send. Reception confirms your visit.',
    links: [['Open the consultation form', '/book-appointment/']],
  },
];

function VisitStepper() {
  const [position, setPosition] = useState({ index: 0, direction: 0 });
  const reduced = useReducedMotion();
  const heading = useRef(null);
  const { index, direction } = position;
  const active = steps[index];
  const transition = reduced ? { duration: 0 } : { type: 'spring', stiffness: 360, damping: 32 };

  useEffect(() => {
    if (direction) heading.current?.focus({ preventScroll: true });
  }, [position]);

  const goTo = next => {
    if (next !== index && next >= 0 && next < steps.length) {
      setPosition({ index: next, direction: Math.sign(next - index) });
    }
  };

  return (
    <>
      <header>
        <p>Aastha interaction study</p>
        <h1>Prepare for your visit</h1>
        <p>Three steps from choosing a clinic to preparing your consultation request.</p>
      </header>
      <nav className="step-rail" aria-label="Visit preparation steps">
        <motion.div className="step-marker" aria-hidden="true" initial={false}
          animate={{ x: index * 100 + '%' }} transition={transition} />
        {steps.map(({ label }, i) => (
          <button type="button" key={label} aria-current={i === index ? 'step' : undefined}
            aria-controls="step-detail" onClick={() => goTo(i)}>
            <span aria-hidden="true">{i + 1}</span> {label}
          </button>
        ))}
      </nav>
      <motion.section id="step-detail" key={index} aria-labelledby="step-heading"
        initial={direction && !reduced ? { x: direction * 10 } : false}
        animate={{ x: 0 }} transition={transition}>
        <h2 id="step-heading" ref={heading} tabIndex={-1}>{active.title}</h2>
        <p>{active.description}</p>
        <ul>
          {active.links.map(([label, path]) => (
            <li key={path}><a href={new URL(path, 'http://127.0.0.1:8811').href}>{label}</a></li>
          ))}
        </ul>
      </motion.section>
      <footer>
        <button type="button" disabled={index === 0} onClick={() => goTo(index - 1)}>Previous step</button>
        {index < steps.length - 1 && <button type="button" onClick={() => goTo(index + 1)}>Next step</button>}
      </footer>
    </>
  );
}

createRoot(document.getElementById('visit-study')).render(<VisitStepper />);
