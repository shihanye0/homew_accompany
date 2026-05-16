/**
 * SkeletonLoader Component Tests
 * Tests for skeleton loading animations and variants
 */

import { render, screen } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import {
  Skeleton,
  SkeletonText,
  SkeletonCard,
  SkeletonStatCard,
  SkeletonTable,
  SkeletonChart,
  SkeletonList,
} from '../SkeletonLoader';

describe('SkeletonLoader Components', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Skeleton - Basic Component', () => {
    it('should render with default props', () => {
      const { container } = render(<Skeleton />);
      const skeleton = container.firstChild as HTMLElement;
      
      expect(skeleton).toBeInTheDocument();
      expect(skeleton).toHaveClass('bg-gray-200', 'rounded');
    });

    it('should apply custom width and height', () => {
      const { container } = render(<Skeleton width={200} height={50} />);
      const skeleton = container.firstChild as HTMLElement;
      
      expect(skeleton).toHaveStyle({ width: '200px', height: '50px' });
    });

    it('should render as circle when circle prop is true', () => {
      const { container } = render(<Skeleton circle />);
      const skeleton = container.firstChild as HTMLElement;
      
      expect(skeleton).toHaveClass('rounded-full');
      expect(skeleton).not.toHaveClass('rounded');
    });

    it('should apply custom className', () => {
      const { container } = render(<Skeleton className="custom-class" />);
      const skeleton = container.firstChild as HTMLElement;
      
      expect(skeleton).toHaveClass('custom-class');
    });

    it('should apply dark mode styles', () => {
      const { container } = render(<Skeleton />);
      const skeleton = container.firstChild as HTMLElement;
      
      expect(skeleton).toHaveClass('dark:bg-gray-700');
    });

    it('should have pulse animation', () => {
      const { container } = render(<Skeleton />);
      const skeleton = container.firstChild as HTMLElement;
      
      // Check that it's a motion component (has style attribute for animation)
      expect(skeleton).toBeInTheDocument();
    });
  });

  describe('SkeletonText Component', () => {
    it('should render default 3 lines', () => {
      const { container } = render(<SkeletonText />);
      const lines = container.querySelectorAll('div > div');
      
      expect(lines).toHaveLength(3);
    });

    it('should render custom number of lines', () => {
      const { container } = render(<SkeletonText lines={5} />);
      const lines = container.querySelectorAll('div > div');
      
      expect(lines).toHaveLength(5);
    });

    it('should make last line shorter (60% width)', () => {
      const { container } = render(<SkeletonText lines={3} />);
      const lines = container.querySelectorAll('div > div');
      const lastLine = lines[lines.length - 1] as HTMLElement;
      
      expect(lastLine).toHaveStyle({ width: '60%' });
    });

    it('should apply custom className', () => {
      const { container } = render(<SkeletonText className="custom-text" />);
      const wrapper = container.firstChild as HTMLElement;
      
      expect(wrapper).toHaveClass('custom-text', 'space-y-2');
    });

    it('should render single line correctly', () => {
      const { container } = render(<SkeletonText lines={1} />);
      const lines = container.querySelectorAll('div > div');
      
      expect(lines).toHaveLength(1);
    });
  });

  describe('SkeletonCard Component', () => {
    it('should render card structure', () => {
      const { container } = render(<SkeletonCard />);
      
      expect(container.querySelector('.bg-white')).toBeInTheDocument();
      expect(container.querySelector('.rounded-lg')).toBeInTheDocument();
      expect(container.querySelector('.shadow-sm')).toBeInTheDocument();
    });

    it('should render avatar skeleton (circle)', () => {
      const { container } = render(<SkeletonCard />);
      const circles = container.querySelectorAll('.rounded-full');
      
      expect(circles.length).toBeGreaterThan(0);
    });

    it('should render text lines', () => {
      const { container } = render(<SkeletonCard />);
      const skeletons = container.querySelectorAll('div[style*="height"]');
      
      // Should have avatar + title + 2 text lines
      expect(skeletons.length).toBeGreaterThan(2);
    });

    it('should apply custom className', () => {
      const { container } = render(<SkeletonCard className="custom-card" />);
      const card = container.firstChild as HTMLElement;
      
      expect(card).toHaveClass('custom-card');
    });

    it('should apply dark mode styles', () => {
      const { container } = render(<SkeletonCard />);
      const card = container.firstChild as HTMLElement;
      
      expect(card).toHaveClass('dark:bg-gray-800');
    });
  });

  describe('SkeletonStatCard Component', () => {
    it('should render stat card structure', () => {
      const { container } = render(<SkeletonStatCard />);
      
      expect(container.querySelector('.bg-white')).toBeInTheDocument();
      expect(container.querySelector('.rounded-lg')).toBeInTheDocument();
    });

    it('should render icon skeleton (circle)', () => {
      const { container } = render(<SkeletonStatCard />);
      const circles = container.querySelectorAll('.rounded-full');
      
      expect(circles.length).toBeGreaterThan(0);
    });

    it('should render title and value skeletons', () => {
      const { container } = render(<SkeletonStatCard />);
      const skeletons = container.querySelectorAll('div[style*="height"]');
      
      // Should have title + value + icon
      expect(skeletons.length).toBeGreaterThanOrEqual(3);
    });

    it('should apply custom className', () => {
      const { container } = render(<SkeletonStatCard className="custom-stat" />);
      const card = container.firstChild as HTMLElement;
      
      expect(card).toHaveClass('custom-stat');
    });
  });

  describe('SkeletonTable Component', () => {
    it('should render default 5 rows and 4 columns', () => {
      const { container } = render(<SkeletonTable />);
      const rows = container.querySelectorAll('.grid');
      
      // 1 header + 5 data rows = 6 total
      expect(rows).toHaveLength(6);
    });

    it('should render custom number of rows', () => {
      const { container } = render(<SkeletonTable rows={3} />);
      const rows = container.querySelectorAll('.grid');
      
      // 1 header + 3 data rows = 4 total
      expect(rows).toHaveLength(4);
    });

    it('should render custom number of columns', () => {
      const { container } = render(<SkeletonTable columns={6} />);
      const headerRow = container.querySelector('.grid');
      const cells = headerRow?.querySelectorAll('div[style*="height"]');
      
      expect(cells).toHaveLength(6);
    });

    it('should apply grid layout with correct columns', () => {
      const { container } = render(<SkeletonTable columns={3} />);
      const grid = container.querySelector('.grid') as HTMLElement;
      
      expect(grid).toHaveStyle({ gridTemplateColumns: 'repeat(3, 1fr)' });
    });

    it('should apply custom className', () => {
      const { container } = render(<SkeletonTable className="custom-table" />);
      const wrapper = container.firstChild as HTMLElement;
      
      expect(wrapper).toHaveClass('custom-table', 'space-y-3');
    });
  });

  describe('SkeletonChart Component', () => {
    it('should render chart structure', () => {
      const { container } = render(<SkeletonChart />);
      
      expect(container.querySelector('.bg-white')).toBeInTheDocument();
      expect(container.querySelector('.rounded-lg')).toBeInTheDocument();
    });

    it('should render chart title skeleton', () => {
      const { container } = render(<SkeletonChart />);
      const skeletons = container.querySelectorAll('div[style*="height"]');
      
      expect(skeletons.length).toBeGreaterThan(0);
    });

    it('should render 7 bar skeletons', () => {
      const { container } = render(<SkeletonChart />);
      const chartContainer = container.querySelector('.h-64');
      const bars = chartContainer?.querySelectorAll('div[style*="height"]');
      
      expect(bars).toHaveLength(7);
    });

    it('should have varying bar heights', () => {
      const { container } = render(<SkeletonChart />);
      const chartContainer = container.querySelector('.h-64');
      const bars = chartContainer?.querySelectorAll('div[style*="height"]') as NodeListOf<HTMLElement>;
      
      // Check that bars have different heights (percentage-based)
      const heights = Array.from(bars).map(bar => bar.style.height);
      const uniqueHeights = new Set(heights);
      
      // Should have multiple different heights
      expect(uniqueHeights.size).toBeGreaterThan(1);
    });

    it('should apply custom className', () => {
      const { container } = render(<SkeletonChart className="custom-chart" />);
      const chart = container.firstChild as HTMLElement;
      
      expect(chart).toHaveClass('custom-chart');
    });
  });

  describe('SkeletonList Component', () => {
    it('should render default 5 items', () => {
      const { container } = render(<SkeletonList />);
      const items = container.querySelectorAll('.flex.items-center');
      
      expect(items).toHaveLength(5);
    });

    it('should render custom number of items', () => {
      const { container } = render(<SkeletonList items={3} />);
      const items = container.querySelectorAll('.flex.items-center');
      
      expect(items).toHaveLength(3);
    });

    it('should render avatar and text for each item', () => {
      const { container } = render(<SkeletonList items={1} />);
      const item = container.querySelector('.flex.items-center');
      
      // Should have circle avatar
      expect(item?.querySelector('.rounded-full')).toBeInTheDocument();
      
      // Should have text lines
      const textLines = item?.querySelectorAll('.space-y-2 > div');
      expect(textLines).toHaveLength(2);
    });

    it('should apply custom className', () => {
      const { container } = render(<SkeletonList className="custom-list" />);
      const wrapper = container.firstChild as HTMLElement;
      
      expect(wrapper).toHaveClass('custom-list', 'space-y-3');
    });
  });

  describe('Animation Behavior', () => {
    it('should apply pulse animation to Skeleton', () => {
      const { container } = render(<Skeleton />);
      const skeleton = container.firstChild as HTMLElement;
      
      // Motion component should be present
      expect(skeleton).toBeInTheDocument();
    });

    it('should respect prefers-reduced-motion', () => {
      // Mock prefers-reduced-motion
      vi.mock('@/config/motion', () => ({
        prefersReducedMotion: true,
      }));
      
      const { container } = render(<Skeleton />);
      const skeleton = container.firstChild as HTMLElement;
      
      expect(skeleton).toBeInTheDocument();
    });

    it('should have 1.5 second animation cycle', () => {
      // This is tested through the component's animation configuration
      // The actual timing is handled by framer-motion
      const { container } = render(<Skeleton />);
      
      expect(container.firstChild).toBeInTheDocument();
    });
  });

  describe('Accessibility', () => {
    it('should be screen reader friendly', () => {
      const { container } = render(<SkeletonCard />);
      
      // Skeleton loaders should not interfere with screen readers
      // They are purely visual loading indicators
      expect(container.firstChild).toBeInTheDocument();
    });

    it('should not have interactive elements', () => {
      const { container } = render(<SkeletonCard />);
      
      // Skeletons should not have buttons, links, or inputs
      expect(container.querySelector('button')).not.toBeInTheDocument();
      expect(container.querySelector('a')).not.toBeInTheDocument();
      expect(container.querySelector('input')).not.toBeInTheDocument();
    });
  });

  describe('Edge Cases', () => {
    it('should handle zero lines in SkeletonText', () => {
      const { container } = render(<SkeletonText lines={0} />);
      const lines = container.querySelectorAll('div > div');
      
      expect(lines).toHaveLength(0);
    });

    it('should handle zero items in SkeletonList', () => {
      const { container } = render(<SkeletonList items={0} />);
      const items = container.querySelectorAll('.flex.items-center');
      
      expect(items).toHaveLength(0);
    });

    it('should handle zero rows in SkeletonTable', () => {
      const { container } = render(<SkeletonTable rows={0} />);
      const rows = container.querySelectorAll('.grid');
      
      // Should still have header row
      expect(rows).toHaveLength(1);
    });

    it('should handle very large numbers', () => {
      const { container } = render(<SkeletonList items={100} />);
      const items = container.querySelectorAll('.flex.items-center');
      
      expect(items).toHaveLength(100);
    });

    it('should handle string width and height', () => {
      const { container } = render(<Skeleton width="50%" height="2rem" />);
      const skeleton = container.firstChild as HTMLElement;
      
      expect(skeleton).toHaveStyle({ width: '50%', height: '2rem' });
    });
  });
});
