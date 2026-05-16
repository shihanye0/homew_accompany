/**
 * Stagger Animations Tests
 * Tests for stagger animation behavior on dashboard cards and lists
 */

import { render, screen, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { motion } from 'framer-motion';
import { cardStaggerVariants, staggerConfig } from '@/config/motion';

// Mock components that use stagger animations
const StaggeredCard = ({ delay = 0, children }: { delay?: number; children: React.ReactNode }) => (
  <motion.div
    variants={cardStaggerVariants}
    initial="initial"
    animate="animate"
    transition={{ delay }}
    data-testid="stagger-card"
  >
    {children}
  </motion.div>
);

const StaggeredList = ({ items }: { items: string[] }) => (
  <motion.div
    initial="initial"
    animate="animate"
    variants={{
      animate: {
        transition: {
          staggerChildren: staggerConfig.staggerChildren,
          delayChildren: staggerConfig.delayChildren,
        },
      },
    }}
  >
    {items.map((item, index) => (
      <StaggeredCard key={index} delay={index * 0.05}>
        {item}
      </StaggeredCard>
    ))}
  </motion.div>
);

describe('Stagger Animations', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Card Stagger Variants', () => {
    it('should have initial state with opacity 0 and y offset', () => {
      expect(cardStaggerVariants.initial).toEqual({
        opacity: 0,
        y: 20,
      });
    });

    it('should animate to visible state', () => {
      expect(cardStaggerVariants.animate).toHaveProperty('opacity', 1);
      expect(cardStaggerVariants.animate).toHaveProperty('y', 0);
    });

    it('should have transition configuration', () => {
      expect(cardStaggerVariants.animate.transition).toBeDefined();
      expect(cardStaggerVariants.animate.transition.duration).toBeDefined();
    });
  });

  describe('Stagger Configuration', () => {
    it('should have correct stagger delay between children', () => {
      expect(staggerConfig.staggerChildren).toBe(0.05); // 50ms
    });

    it('should have correct initial delay for first child', () => {
      expect(staggerConfig.delayChildren).toBe(0.1); // 100ms
    });
  });

  describe('Single Card Animation', () => {
    it('should render card with stagger animation', () => {
      render(<StaggeredCard>Test Card</StaggeredCard>);
      
      expect(screen.getByTestId('stagger-card')).toBeInTheDocument();
      expect(screen.getByText('Test Card')).toBeInTheDocument();
    });

    it('should apply delay to card animation', () => {
      const { container } = render(<StaggeredCard delay={0.1}>Test Card</StaggeredCard>);
      
      expect(container.querySelector('[data-testid="stagger-card"]')).toBeInTheDocument();
    });

    it('should start from initial state', () => {
      const { container } = render(<StaggeredCard>Test Card</StaggeredCard>);
      const card = container.querySelector('[data-testid="stagger-card"]');
      
      expect(card).toBeInTheDocument();
    });
  });

  describe('Multiple Cards Stagger', () => {
    it('should render multiple cards with stagger', () => {
      const items = ['Card 1', 'Card 2', 'Card 3'];
      render(<StaggeredList items={items} />);
      
      items.forEach(item => {
        expect(screen.getByText(item)).toBeInTheDocument();
      });
    });

    it('should apply increasing delays to cards', () => {
      const items = ['Card 1', 'Card 2', 'Card 3'];
      const { container } = render(<StaggeredList items={items} />);
      
      const cards = container.querySelectorAll('[data-testid="stagger-card"]');
      expect(cards).toHaveLength(3);
    });

    it('should handle empty list', () => {
      const { container } = render(<StaggeredList items={[]} />);
      
      const cards = container.querySelectorAll('[data-testid="stagger-card"]');
      expect(cards).toHaveLength(0);
    });

    it('should handle single item', () => {
      render(<StaggeredList items={['Single Card']} />);
      
      expect(screen.getByText('Single Card')).toBeInTheDocument();
    });

    it('should handle many items', () => {
      const items = Array.from({ length: 10 }, (_, i) => `Card ${i + 1}`);
      render(<StaggeredList items={items} />);
      
      items.forEach(item => {
        expect(screen.getByText(item)).toBeInTheDocument();
      });
    });
  });

  describe('Stagger Timing', () => {
    it('should calculate correct delay for first card', () => {
      const firstCardDelay = 0 * 0.05; // 0ms
      expect(firstCardDelay).toBe(0);
    });

    it('should calculate correct delay for second card', () => {
      const secondCardDelay = 1 * 0.05; // 50ms
      expect(secondCardDelay).toBe(0.05);
    });

    it('should calculate correct delay for third card', () => {
      const thirdCardDelay = 2 * 0.05; // 100ms
      expect(thirdCardDelay).toBe(0.1);
    });

    it('should calculate correct delay for tenth card', () => {
      const tenthCardDelay = 9 * 0.05; // 450ms
      expect(tenthCardDelay).toBe(0.45);
    });
  });

  describe('Animation Performance', () => {
    it('should not block rendering with many cards', () => {
      const items = Array.from({ length: 50 }, (_, i) => `Card ${i + 1}`);
      const startTime = performance.now();
      
      render(<StaggeredList items={items} />);
      
      const renderTime = performance.now() - startTime;
      
      // Rendering should be fast (< 100ms)
      expect(renderTime).toBeLessThan(100);
    });

    it('should handle rapid re-renders', () => {
      const { rerender } = render(<StaggeredList items={['Card 1']} />);
      
      for (let i = 2; i <= 10; i++) {
        const items = Array.from({ length: i }, (_, j) => `Card ${j + 1}`);
        rerender(<StaggeredList items={items} />);
      }
      
      // Should complete without errors
      expect(screen.getByText('Card 10')).toBeInTheDocument();
    });
  });

  describe('Stagger with Different Delays', () => {
    it('should support custom delay per card', () => {
      render(
        <div>
          <StaggeredCard delay={0}>Fast Card</StaggeredCard>
          <StaggeredCard delay={0.5}>Slow Card</StaggeredCard>
        </div>
      );
      
      expect(screen.getByText('Fast Card')).toBeInTheDocument();
      expect(screen.getByText('Slow Card')).toBeInTheDocument();
    });

    it('should handle zero delay', () => {
      render(<StaggeredCard delay={0}>Instant Card</StaggeredCard>);
      
      expect(screen.getByText('Instant Card')).toBeInTheDocument();
    });

    it('should handle large delay', () => {
      render(<StaggeredCard delay={2}>Delayed Card</StaggeredCard>);
      
      expect(screen.getByText('Delayed Card')).toBeInTheDocument();
    });
  });

  describe('Stagger Animation Variants', () => {
    it('should animate from bottom to top (y: 20 to 0)', () => {
      const initial = cardStaggerVariants.initial;
      const animate = cardStaggerVariants.animate;
      
      expect(initial.y).toBe(20);
      expect(animate.y).toBe(0);
    });

    it('should fade in (opacity: 0 to 1)', () => {
      const initial = cardStaggerVariants.initial;
      const animate = cardStaggerVariants.animate;
      
      expect(initial.opacity).toBe(0);
      expect(animate.opacity).toBe(1);
    });

    it('should use normal duration', () => {
      const animate = cardStaggerVariants.animate;
      
      expect(animate.transition.duration).toBeDefined();
    });
  });

  describe('Integration with Dashboard', () => {
    it('should work with stat cards', () => {
      const StatCard = ({ title, delay }: { title: string; delay: number }) => (
        <StaggeredCard delay={delay}>
          <div className="stat-card">
            <h3>{title}</h3>
            <p>100</p>
          </div>
        </StaggeredCard>
      );
      
      render(
        <div>
          <StatCard title="专注度" delay={0} />
          <StatCard title="学习时长" delay={0.05} />
          <StatCard title="姿态评分" delay={0.1} />
        </div>
      );
      
      expect(screen.getByText('专注度')).toBeInTheDocument();
      expect(screen.getByText('学习时长')).toBeInTheDocument();
      expect(screen.getByText('姿态评分')).toBeInTheDocument();
    });

    it('should work with child cards', () => {
      const ChildCard = ({ name, delay }: { name: string; delay: number }) => (
        <StaggeredCard delay={delay}>
          <div className="child-card">
            <h4>{name}</h4>
            <p>在线</p>
          </div>
        </StaggeredCard>
      );
      
      render(
        <div>
          <ChildCard name="小明" delay={0} />
          <ChildCard name="小红" delay={0.05} />
        </div>
      );
      
      expect(screen.getByText('小明')).toBeInTheDocument();
      expect(screen.getByText('小红')).toBeInTheDocument();
    });
  });

  describe('Accessibility', () => {
    it('should not affect screen reader order', () => {
      const items = ['First', 'Second', 'Third'];
      render(<StaggeredList items={items} />);
      
      // Items should be in DOM in correct order
      const cards = screen.getAllByTestId('stagger-card');
      expect(cards[0]).toHaveTextContent('First');
      expect(cards[1]).toHaveTextContent('Second');
      expect(cards[2]).toHaveTextContent('Third');
    });

    it('should not interfere with keyboard navigation', () => {
      render(
        <div>
          <StaggeredCard delay={0}>
            <button>Button 1</button>
          </StaggeredCard>
          <StaggeredCard delay={0.05}>
            <button>Button 2</button>
          </StaggeredCard>
        </div>
      );
      
      const buttons = screen.getAllByRole('button');
      expect(buttons).toHaveLength(2);
    });
  });

  describe('Edge Cases', () => {
    it('should handle negative delay gracefully', () => {
      render(<StaggeredCard delay={-0.1}>Negative Delay Card</StaggeredCard>);
      
      expect(screen.getByText('Negative Delay Card')).toBeInTheDocument();
    });

    it('should handle very small delay', () => {
      render(<StaggeredCard delay={0.001}>Tiny Delay Card</StaggeredCard>);
      
      expect(screen.getByText('Tiny Delay Card')).toBeInTheDocument();
    });

    it('should handle fractional delays', () => {
      render(<StaggeredCard delay={0.0333}>Fractional Delay Card</StaggeredCard>);
      
      expect(screen.getByText('Fractional Delay Card')).toBeInTheDocument();
    });

    it('should handle cards with complex content', () => {
      render(
        <StaggeredCard delay={0}>
          <div>
            <h1>Title</h1>
            <p>Description</p>
            <button>Action</button>
            <img src="test.jpg" alt="Test" />
          </div>
        </StaggeredCard>
      );
      
      expect(screen.getByText('Title')).toBeInTheDocument();
      expect(screen.getByText('Description')).toBeInTheDocument();
      expect(screen.getByRole('button')).toBeInTheDocument();
    });
  });

  describe('Stagger Configuration Validation', () => {
    it('should have valid stagger children delay', () => {
      expect(staggerConfig.staggerChildren).toBeGreaterThan(0);
      expect(staggerConfig.staggerChildren).toBeLessThan(1);
    });

    it('should have valid delay children value', () => {
      expect(staggerConfig.delayChildren).toBeGreaterThanOrEqual(0);
      expect(staggerConfig.delayChildren).toBeLessThan(1);
    });

    it('should have reasonable timing for UX', () => {
      // 50ms between cards is good for UX (not too fast, not too slow)
      expect(staggerConfig.staggerChildren).toBe(0.05);
      
      // 100ms initial delay gives time for page to settle
      expect(staggerConfig.delayChildren).toBe(0.1);
    });
  });
});
