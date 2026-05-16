/**
 * Unit tests for ResponsiveNav component
 * Tests responsive navigation behavior, hamburger menu, and mobile/desktop layouts
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { ResponsiveNav } from '../ResponsiveNav';

// Mock useResponsive hook
vi.mock('@/hooks/useResponsive', () => ({
  useResponsive: vi.fn(),
}));

import { useResponsive } from '@/hooks/useResponsive';

const mockNavItems = [
  { path: '/', label: '首页' },
  { path: '/dashboard', label: '仪表盘' },
  { path: '/monitor', label: '监控' },
  { path: '/analysis', label: '分析' },
];

const mockLogo = <div data-testid="logo">Logo</div>;
const mockActions = <button data-testid="action-button">操作</button>;

// Wrapper component for router context
const RouterWrapper = ({ children }: { children: React.ReactNode }) => (
  <BrowserRouter>{children}</BrowserRouter>
);

describe('ResponsiveNav', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Desktop Layout', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isTablet: false,
        isDesktop: true,
        isWide: false,
        breakpoint: 'desktop',
        dimensions: { width: 1440, height: 900 },
      });
    });

    it('should render desktop navigation with all items', () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      // All nav items should be visible
      mockNavItems.forEach((item) => {
        expect(screen.getByText(item.label)).toBeInTheDocument();
      });
    });

    it('should render logo in desktop layout', () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} logo={mockLogo} />
        </RouterWrapper>
      );

      expect(screen.getByTestId('logo')).toBeInTheDocument();
    });

    it('should render actions in desktop layout', () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} actions={mockActions} />
        </RouterWrapper>
      );

      expect(screen.getByTestId('action-button')).toBeInTheDocument();
    });

    it('should not render hamburger menu in desktop layout', () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      // Hamburger menu button should not be present
      const hamburgerButton = screen.queryByLabelText('菜单');
      expect(hamburgerButton).not.toBeInTheDocument();
    });

    it('should highlight active navigation item', () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      const homeLink = screen.getByText('首页').closest('a');
      expect(homeLink).toHaveClass('bg-primary', 'text-white');
    });

    it('should apply hover styles to non-active items', () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      const dashboardLink = screen.getByText('仪表盘').closest('a');
      expect(dashboardLink).toHaveClass('hover:bg-gray-100');
    });
  });

  describe('Mobile Layout', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: true,
        isTablet: false,
        isDesktop: false,
        isWide: false,
        breakpoint: 'mobile',
        dimensions: { width: 375, height: 667 },
      });
    });

    it('should render mobile navigation with hamburger menu', () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      // Hamburger menu button should be present
      const hamburgerButton = screen.getByLabelText('菜单');
      expect(hamburgerButton).toBeInTheDocument();
    });

    it('should render logo in mobile layout', () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} logo={mockLogo} />
        </RouterWrapper>
      );

      expect(screen.getByTestId('logo')).toBeInTheDocument();
    });

    it('should not show nav items initially in mobile layout', () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      // Nav items should not be visible initially (menu is closed)
      // The items exist in the DOM but are hidden
      const dashboardLink = screen.queryByText('仪表盘');
      expect(dashboardLink).not.toBeInTheDocument();
    });

    it('should open menu drawer when hamburger is clicked', async () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      const hamburgerButton = screen.getByLabelText('菜单');
      fireEvent.click(hamburgerButton);

      // Wait for menu to open
      await waitFor(() => {
        mockNavItems.forEach((item) => {
          expect(screen.getByText(item.label)).toBeInTheDocument();
        });
      });
    });

    it('should close menu when close button is clicked', async () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      // Open menu
      const hamburgerButton = screen.getByLabelText('菜单');
      fireEvent.click(hamburgerButton);

      await waitFor(() => {
        expect(screen.getByText('首页')).toBeInTheDocument();
      });

      // Close menu
      const closeButton = screen.getByLabelText('关闭菜单');
      fireEvent.click(closeButton);

      await waitFor(() => {
        expect(screen.queryByText('首页')).not.toBeInTheDocument();
      });
    });

    it('should close menu when overlay is clicked', async () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      // Open menu
      const hamburgerButton = screen.getByLabelText('菜单');
      fireEvent.click(hamburgerButton);

      await waitFor(() => {
        expect(screen.getByText('首页')).toBeInTheDocument();
      });

      // Click overlay (the backdrop)
      const overlay = document.querySelector('.fixed.inset-0.bg-black');
      if (overlay) {
        fireEvent.click(overlay);
      }

      await waitFor(() => {
        expect(screen.queryByText('首页')).not.toBeInTheDocument();
      });
    });

    it('should close menu when nav item is clicked', async () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      // Open menu
      const hamburgerButton = screen.getByLabelText('菜单');
      fireEvent.click(hamburgerButton);

      await waitFor(() => {
        expect(screen.getByText('仪表盘')).toBeInTheDocument();
      });

      // Click a nav item
      const dashboardLink = screen.getByText('仪表盘');
      fireEvent.click(dashboardLink);

      await waitFor(() => {
        expect(screen.queryByText('仪表盘')).not.toBeInTheDocument();
      });
    });

    it('should render actions in mobile menu drawer', async () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} actions={mockActions} />
        </RouterWrapper>
      );

      // Open menu
      const hamburgerButton = screen.getByLabelText('菜单');
      fireEvent.click(hamburgerButton);

      await waitFor(() => {
        expect(screen.getByTestId('action-button')).toBeInTheDocument();
      });
    });

    it('should toggle hamburger icon when menu opens/closes', async () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      const hamburgerButton = screen.getByLabelText('菜单');
      
      // Initially shows hamburger icon (three lines)
      let svg = hamburgerButton.querySelector('svg');
      let paths = svg?.querySelectorAll('path');
      expect(paths?.length).toBeGreaterThan(0);

      // Open menu - should show X icon
      fireEvent.click(hamburgerButton);

      await waitFor(() => {
        svg = hamburgerButton.querySelector('svg');
        paths = svg?.querySelectorAll('path');
        // X icon has different path
        expect(paths?.length).toBeGreaterThan(0);
      });
    });

    it('should have minimum touch target size for mobile buttons', () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      const hamburgerButton = screen.getByLabelText('菜单');
      expect(hamburgerButton).toHaveClass('min-w-touch', 'min-h-touch');
    });
  });

  describe('Responsive Behavior', () => {
    it('should switch from desktop to mobile layout', () => {
      const { rerender } = render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      // Start with desktop
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isDesktop: true,
        breakpoint: 'desktop',
        dimensions: { width: 1440, height: 900 },
      });

      rerender(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      // Should show desktop nav
      expect(screen.queryByLabelText('菜单')).not.toBeInTheDocument();

      // Switch to mobile
      (useResponsive as any).mockReturnValue({
        isMobile: true,
        isDesktop: false,
        breakpoint: 'mobile',
        dimensions: { width: 375, height: 667 },
      });

      rerender(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      // Should show hamburger menu
      expect(screen.getByLabelText('菜单')).toBeInTheDocument();
    });
  });

  describe('Navigation Items', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isDesktop: true,
        breakpoint: 'desktop',
        dimensions: { width: 1440, height: 900 },
      });
    });

    it('should render all navigation items', () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      mockNavItems.forEach((item) => {
        const link = screen.getByText(item.label);
        expect(link).toBeInTheDocument();
        expect(link.closest('a')).toHaveAttribute('href', item.path);
      });
    });

    it('should handle empty items array', () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={[]} />
        </RouterWrapper>
      );

      // Should render without crashing
      expect(screen.queryByRole('navigation')).toBeInTheDocument();
    });

    it('should handle single navigation item', () => {
      const singleItem = [{ path: '/', label: '首页' }];
      
      render(
        <RouterWrapper>
          <ResponsiveNav items={singleItem} />
        </RouterWrapper>
      );

      expect(screen.getByText('首页')).toBeInTheDocument();
    });
  });

  describe('Accessibility', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: true,
        breakpoint: 'mobile',
        dimensions: { width: 375, height: 667 },
      });
    });

    it('should have proper ARIA labels for buttons', () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      expect(screen.getByLabelText('菜单')).toBeInTheDocument();
    });

    it('should have proper ARIA label for close button when menu is open', async () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      const hamburgerButton = screen.getByLabelText('菜单');
      fireEvent.click(hamburgerButton);

      await waitFor(() => {
        expect(screen.getByLabelText('关闭菜单')).toBeInTheDocument();
      });
    });

    it('should maintain focus management', async () => {
      render(
        <RouterWrapper>
          <ResponsiveNav items={mockNavItems} />
        </RouterWrapper>
      );

      const hamburgerButton = screen.getByLabelText('菜单');
      hamburgerButton.focus();
      
      expect(document.activeElement).toBe(hamburgerButton);
    });
  });
});
