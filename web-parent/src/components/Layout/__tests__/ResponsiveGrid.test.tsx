/**
 * Unit tests for ResponsiveGrid component
 * Tests responsive grid layouts and column adjustments
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen } from '@testing-library/react';
import { ResponsiveGrid, CustomGrid, ResponsiveContainer } from '../ResponsiveGrid';

// Mock useResponsive hook
vi.mock('@/hooks/useResponsive', () => ({
  useResponsive: vi.fn(),
}));

import { useResponsive } from '@/hooks/useResponsive';

describe('ResponsiveGrid', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Column Layout', () => {
    it('should render 1 column on mobile', () => {
      (useResponsive as any).mockReturnValue({
        isMobile: true,
        isTablet: false,
        isDesktop: false,
        isWide: false,
        breakpoint: 'mobile',
      });

      const { container } = render(
        <ResponsiveGrid>
          <div>Item 1</div>
          <div>Item 2</div>
        </ResponsiveGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid).toHaveClass('grid-cols-1');
      expect(grid).not.toHaveClass('grid-cols-2', 'grid-cols-3', 'grid-cols-4');
    });

    it('should render 2 columns on tablet', () => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isTablet: true,
        isDesktop: false,
        isWide: false,
        breakpoint: 'tablet',
      });

      const { container } = render(
        <ResponsiveGrid>
          <div>Item 1</div>
          <div>Item 2</div>
        </ResponsiveGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid).toHaveClass('grid-cols-2');
      expect(grid).not.toHaveClass('grid-cols-1', 'grid-cols-3', 'grid-cols-4');
    });

    it('should render 3 columns on desktop', () => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isTablet: false,
        isDesktop: true,
        isWide: false,
        breakpoint: 'desktop',
      });

      const { container } = render(
        <ResponsiveGrid>
          <div>Item 1</div>
          <div>Item 2</div>
          <div>Item 3</div>
        </ResponsiveGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid).toHaveClass('grid-cols-3');
      expect(grid).not.toHaveClass('grid-cols-1', 'grid-cols-2', 'grid-cols-4');
    });

    it('should render 4 columns on wide screen', () => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isTablet: false,
        isDesktop: false,
        isWide: true,
        breakpoint: 'wide',
      });

      const { container } = render(
        <ResponsiveGrid>
          <div>Item 1</div>
          <div>Item 2</div>
          <div>Item 3</div>
          <div>Item 4</div>
        </ResponsiveGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid).toHaveClass('grid-cols-4');
      expect(grid).not.toHaveClass('grid-cols-1', 'grid-cols-2', 'grid-cols-3');
    });
  });

  describe('Gap Spacing', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isDesktop: true,
        breakpoint: 'desktop',
      });
    });

    it('should apply small gap', () => {
      const { container } = render(
        <ResponsiveGrid gap="sm">
          <div>Item</div>
        </ResponsiveGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid).toHaveClass('gap-2');
    });

    it('should apply medium gap by default', () => {
      const { container } = render(
        <ResponsiveGrid>
          <div>Item</div>
        </ResponsiveGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid).toHaveClass('gap-4');
    });

    it('should apply large gap', () => {
      const { container } = render(
        <ResponsiveGrid gap="lg">
          <div>Item</div>
        </ResponsiveGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid).toHaveClass('gap-6');
    });
  });

  describe('Custom Classes', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isDesktop: true,
        breakpoint: 'desktop',
      });
    });

    it('should apply custom className', () => {
      const { container } = render(
        <ResponsiveGrid className="custom-class">
          <div>Item</div>
        </ResponsiveGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid).toHaveClass('custom-class');
    });

    it('should preserve grid classes with custom className', () => {
      const { container } = render(
        <ResponsiveGrid className="custom-class">
          <div>Item</div>
        </ResponsiveGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid).toHaveClass('grid', 'custom-class');
    });
  });

  describe('Children Rendering', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isDesktop: true,
        breakpoint: 'desktop',
      });
    });

    it('should render all children', () => {
      render(
        <ResponsiveGrid>
          <div>Item 1</div>
          <div>Item 2</div>
          <div>Item 3</div>
        </ResponsiveGrid>
      );

      expect(screen.getByText('Item 1')).toBeInTheDocument();
      expect(screen.getByText('Item 2')).toBeInTheDocument();
      expect(screen.getByText('Item 3')).toBeInTheDocument();
    });

    it('should handle empty children', () => {
      const { container } = render(<ResponsiveGrid>{null}</ResponsiveGrid>);

      const grid = container.firstChild as HTMLElement;
      expect(grid).toBeInTheDocument();
      expect(grid).toHaveClass('grid');
    });
  });
});

describe('CustomGrid', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Custom Column Configuration', () => {
    it('should use custom mobile columns', () => {
      (useResponsive as any).mockReturnValue({
        breakpoint: 'mobile',
      });

      const { container } = render(
        <CustomGrid cols={{ mobile: 2 }}>
          <div>Item</div>
        </CustomGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid.style.gridTemplateColumns).toBe('repeat(2, minmax(0, 1fr))');
    });

    it('should use custom tablet columns', () => {
      (useResponsive as any).mockReturnValue({
        breakpoint: 'tablet',
      });

      const { container } = render(
        <CustomGrid cols={{ tablet: 3 }}>
          <div>Item</div>
        </CustomGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid.style.gridTemplateColumns).toBe('repeat(3, minmax(0, 1fr))');
    });

    it('should use custom desktop columns', () => {
      (useResponsive as any).mockReturnValue({
        breakpoint: 'desktop',
      });

      const { container } = render(
        <CustomGrid cols={{ desktop: 4 }}>
          <div>Item</div>
        </CustomGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid.style.gridTemplateColumns).toBe('repeat(4, minmax(0, 1fr))');
    });

    it('should use custom wide columns', () => {
      (useResponsive as any).mockReturnValue({
        breakpoint: 'wide',
      });

      const { container } = render(
        <CustomGrid cols={{ wide: 5 }}>
          <div>Item</div>
        </CustomGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid.style.gridTemplateColumns).toBe('repeat(5, minmax(0, 1fr))');
    });

    it('should use default columns when not specified', () => {
      (useResponsive as any).mockReturnValue({
        breakpoint: 'mobile',
      });

      const { container } = render(
        <CustomGrid>
          <div>Item</div>
        </CustomGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid.style.gridTemplateColumns).toBe('repeat(1, minmax(0, 1fr))');
    });
  });

  describe('Gap and Classes', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        breakpoint: 'desktop',
      });
    });

    it('should apply gap classes', () => {
      const { container } = render(
        <CustomGrid gap="lg">
          <div>Item</div>
        </CustomGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid).toHaveClass('gap-6');
    });

    it('should apply custom className', () => {
      const { container } = render(
        <CustomGrid className="custom-grid">
          <div>Item</div>
        </CustomGrid>
      );

      const grid = container.firstChild as HTMLElement;
      expect(grid).toHaveClass('custom-grid');
    });
  });
});

describe('ResponsiveContainer', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Max Width and Padding', () => {
    it('should apply mobile max-width and padding', () => {
      (useResponsive as any).mockReturnValue({
        isMobile: true,
        isTablet: false,
      });

      const { container } = render(
        <ResponsiveContainer>
          <div>Content</div>
        </ResponsiveContainer>
      );

      const wrapper = container.firstChild as HTMLElement;
      expect(wrapper).toHaveClass('max-w-mobile', 'px-4');
    });

    it('should apply tablet max-width and padding', () => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isTablet: true,
      });

      const { container } = render(
        <ResponsiveContainer>
          <div>Content</div>
        </ResponsiveContainer>
      );

      const wrapper = container.firstChild as HTMLElement;
      expect(wrapper).toHaveClass('max-w-tablet', 'px-6');
    });

    it('should apply desktop max-width and padding', () => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isTablet: false,
      });

      const { container } = render(
        <ResponsiveContainer>
          <div>Content</div>
        </ResponsiveContainer>
      );

      const wrapper = container.firstChild as HTMLElement;
      expect(wrapper).toHaveClass('max-w-desktop', 'px-8');
    });

    it('should not apply padding when padding=false', () => {
      (useResponsive as any).mockReturnValue({
        isMobile: true,
        isTablet: false,
      });

      const { container } = render(
        <ResponsiveContainer padding={false}>
          <div>Content</div>
        </ResponsiveContainer>
      );

      const wrapper = container.firstChild as HTMLElement;
      expect(wrapper).toHaveClass('max-w-mobile');
      expect(wrapper).not.toHaveClass('px-4');
    });
  });

  describe('Common Classes', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isTablet: false,
      });
    });

    it('should always apply mx-auto and w-full', () => {
      const { container } = render(
        <ResponsiveContainer>
          <div>Content</div>
        </ResponsiveContainer>
      );

      const wrapper = container.firstChild as HTMLElement;
      expect(wrapper).toHaveClass('mx-auto', 'w-full');
    });

    it('should apply custom className', () => {
      const { container } = render(
        <ResponsiveContainer className="custom-container">
          <div>Content</div>
        </ResponsiveContainer>
      );

      const wrapper = container.firstChild as HTMLElement;
      expect(wrapper).toHaveClass('custom-container');
    });
  });

  describe('Children Rendering', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isTablet: false,
      });
    });

    it('should render children', () => {
      render(
        <ResponsiveContainer>
          <div>Test Content</div>
        </ResponsiveContainer>
      );

      expect(screen.getByText('Test Content')).toBeInTheDocument();
    });
  });
});
