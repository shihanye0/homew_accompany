/**
 * StatCard Animation Tests
 * Tests for animation behavior in StatCard component
 */

import { render, screen } from '@testing-library/react';
import { motion } from 'framer-motion';
import StatCard from '../StatCard';

// Mock framer-motion to test animation props
jest.mock('framer-motion', () => ({
  motion: {
    div: jest.fn(({ children, ...props }) => <div {...props}>{children}</div>),
  },
}));

describe('StatCard Animations', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('should apply stagger animation with correct delay', () => {
    const delay = 0.05;
    render(
      <StatCard
        title="Test Card"
        value={100}
        delay={delay}
      />
    );

    // Verify motion.div was called with correct transition delay
    expect(motion.div).toHaveBeenCalledWith(
      expect.objectContaining({
        transition: expect.objectContaining({ delay }),
      }),
      expect.anything()
    );
  });

  it('should apply hover scale effect with 150ms duration', () => {
    render(
      <StatCard
        title="Test Card"
        value={100}
      />
    );

    // Verify whileHover prop has correct scale and duration
    expect(motion.div).toHaveBeenCalledWith(
      expect.objectContaining({
        whileHover: expect.objectContaining({
          scale: 1.05,
          transition: expect.objectContaining({ duration: 0.15 }),
        }),
      }),
      expect.anything()
    );
  });

  it('should apply tap scale effect', () => {
    render(
      <StatCard
        title="Test Card"
        value={100}
      />
    );

    // Verify whileTap prop has correct scale
    expect(motion.div).toHaveBeenCalledWith(
      expect.objectContaining({
        whileTap: expect.objectContaining({ scale: 0.98 }),
      }),
      expect.anything()
    );
  });

  it('should use cardStaggerVariants for animation', () => {
    render(
      <StatCard
        title="Test Card"
        value={100}
      />
    );

    // Verify variants are applied
    expect(motion.div).toHaveBeenCalledWith(
      expect.objectContaining({
        variants: expect.any(Object),
        initial: 'initial',
        animate: 'animate',
      }),
      expect.anything()
    );
  });
});
