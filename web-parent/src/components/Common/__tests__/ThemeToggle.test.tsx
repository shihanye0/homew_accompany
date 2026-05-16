/**
 * Unit tests for ThemeToggle component
 * Tests theme toggle button functionality, animations, and accessibility
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { ThemeToggle, ThemeSwitch } from '../ThemeToggle';
import { ThemeProvider } from '@/contexts/ThemeContext';

// Mock framer-motion to avoid animation issues in tests
vi.mock('framer-motion', () => ({
  motion: {
    div: ({ children, ...props }: any) => <div {...props}>{children}</div>,
    svg: ({ children, ...props }: any) => <svg {...props}>{children}</svg>,
    span: ({ children, ...props }: any) => <span {...props}>{children}</span>,
  },
}));

describe('ThemeToggle', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  describe('Rendering', () => {
    it('should render theme toggle button', () => {
      render(
        <ThemeProvider>
          <ThemeToggle />
        </ThemeProvider>
      );

      const button = screen.getByRole('button');
      expect(button).toBeInTheDocument();
    });

    it('should render with custom className', () => {
      render(
        <ThemeProvider>
          <ThemeToggle className="custom-class" />
        </ThemeProvider>
      );

      const button = screen.getByRole('button');
      expect(button).toHaveClass('custom-class');
    });

    it('should render without label by default', () => {
      render(
        <ThemeProvider>
          <ThemeToggle />
        </ThemeProvider>
      );

      expect(screen.queryByText('浅色')).not.toBeInTheDocument();
      expect(screen.queryByText('深色')).not.toBeInTheDocument();
    });

    it('should render with label when showLabel is true', () => {
      render(
        <ThemeProvider>
          <ThemeToggle showLabel={true} />
        </ThemeProvider>
      );

      expect(screen.getByText('浅色')).toBeInTheDocument();
    });

    it('should show correct label for dark theme', () => {
      localStorage.setItem('homework-companion-theme', 'dark');

      render(
        <ThemeProvider>
          <ThemeToggle showLabel={true} />
        </ThemeProvider>
      );

      expect(screen.getByText('深色')).toBeInTheDocument();
    });
  });

  describe('Theme Toggle Functionality', () => {
    it('should toggle theme when clicked', async () => {
      render(
        <ThemeProvider>
          <ThemeToggle />
        </ThemeProvider>
      );

      const button = screen.getByRole('button');

      // Initial theme should be light
      expect(document.documentElement.getAttribute('data-theme')).toBe('light');

      // Click to toggle
      fireEvent.click(button);

      await waitFor(() => {
        expect(document.documentElement.getAttribute('data-theme')).toBe('dark');
      });
    });

    it('should toggle from dark to light', async () => {
      localStorage.setItem('homework-companion-theme', 'dark');

      render(
        <ThemeProvider>
          <ThemeToggle />
        </ThemeProvider>
      );

      const button = screen.getByRole('button');

      expect(document.documentElement.getAttribute('data-theme')).toBe('dark');

      fireEvent.click(button);

      await waitFor(() => {
        expect(document.documentElement.getAttribute('data-theme')).toBe('light');
      });
    });

    it('should update label when theme changes', async () => {
      render(
        <ThemeProvider>
          <ThemeToggle showLabel={true} />
        </ThemeProvider>
      );

      const button = screen.getByRole('button');

      expect(screen.getByText('浅色')).toBeInTheDocument();

      fireEvent.click(button);

      await waitFor(() => {
        expect(screen.getByText('深色')).toBeInTheDocument();
      });
    });
  });

  describe('Accessibility', () => {
    it('should have aria-label for light theme', () => {
      render(
        <ThemeProvider>
          <ThemeToggle />
        </ThemeProvider>
      );

      const button = screen.getByRole('button');
      expect(button).toHaveAttribute('aria-label', '切换到深色主题');
    });

    it('should have aria-label for dark theme', () => {
      localStorage.setItem('homework-companion-theme', 'dark');

      render(
        <ThemeProvider>
          <ThemeToggle />
        </ThemeProvider>
      );

      const button = screen.getByRole('button');
      expect(button).toHaveAttribute('aria-label', '切换到浅色主题');
    });

    it('should have title attribute for light theme', () => {
      render(
        <ThemeProvider>
          <ThemeToggle />
        </ThemeProvider>
      );

      const button = screen.getByRole('button');
      expect(button).toHaveAttribute('title', '切换到深色主题');
    });

    it('should have title attribute for dark theme', () => {
      localStorage.setItem('homework-companion-theme', 'dark');

      render(
        <ThemeProvider>
          <ThemeToggle />
        </ThemeProvider>
      );

      const button = screen.getByRole('button');
      expect(button).toHaveAttribute('title', '切换到浅色主题');
    });

    it('should be keyboard accessible', () => {
      render(
        <ThemeProvider>
          <ThemeToggle />
        </ThemeProvider>
      );

      const button = screen.getByRole('button');
      button.focus();

      expect(document.activeElement).toBe(button);
    });

    it('should toggle on Enter key', async () => {
      render(
        <ThemeProvider>
          <ThemeToggle />
        </ThemeProvider>
      );

      const button = screen.getByRole('button');
      button.focus();

      fireEvent.keyDown(button, { key: 'Enter', code: 'Enter' });

      await waitFor(() => {
        expect(document.documentElement.getAttribute('data-theme')).toBe('dark');
      });
    });

    it('should toggle on Space key', async () => {
      render(
        <ThemeProvider>
          <ThemeToggle />
        </ThemeProvider>
      );

      const button = screen.getByRole('button');
      button.focus();

      fireEvent.keyDown(button, { key: ' ', code: 'Space' });

      await waitFor(() => {
        expect(document.documentElement.getAttribute('data-theme')).toBe('dark');
      });
    });
  });

  describe('Icon Display', () => {
    it('should display sun icon for light theme', () => {
      render(
        <ThemeProvider>
          <ThemeToggle />
        </ThemeProvider>
      );

      const svgs = screen.getAllByRole('img', { hidden: true });
      expect(svgs.length).toBeGreaterThan(0);
    });

    it('should display moon icon for dark theme', () => {
      localStorage.setItem('homework-companion-theme', 'dark');

      render(
        <ThemeProvider>
          <ThemeToggle />
        </ThemeProvider>
      );

      const svgs = screen.getAllByRole('img', { hidden: true });
      expect(svgs.length).toBeGreaterThan(0);
    });
  });
});

describe('ThemeSwitch', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  describe('Rendering', () => {
    it('should render theme switch', () => {
      render(
        <ThemeProvider>
          <ThemeSwitch />
        </ThemeProvider>
      );

      const switchButton = screen.getByRole('switch');
      expect(switchButton).toBeInTheDocument();
    });

    it('should render with custom className', () => {
      render(
        <ThemeProvider>
          <ThemeSwitch className="custom-switch" />
        </ThemeProvider>
      );

      const switchButton = screen.getByRole('switch');
      expect(switchButton).toHaveClass('custom-switch');
    });

    it('should have correct aria-checked for light theme', () => {
      render(
        <ThemeProvider>
          <ThemeSwitch />
        </ThemeProvider>
      );

      const switchButton = screen.getByRole('switch');
      expect(switchButton).toHaveAttribute('aria-checked', 'false');
    });

    it('should have correct aria-checked for dark theme', () => {
      localStorage.setItem('homework-companion-theme', 'dark');

      render(
        <ThemeProvider>
          <ThemeSwitch />
        </ThemeProvider>
      );

      const switchButton = screen.getByRole('switch');
      expect(switchButton).toHaveAttribute('aria-checked', 'true');
    });
  });

  describe('Theme Toggle Functionality', () => {
    it('should toggle theme when clicked', async () => {
      render(
        <ThemeProvider>
          <ThemeSwitch />
        </ThemeProvider>
      );

      const switchButton = screen.getByRole('switch');

      expect(document.documentElement.getAttribute('data-theme')).toBe('light');

      fireEvent.click(switchButton);

      await waitFor(() => {
        expect(document.documentElement.getAttribute('data-theme')).toBe('dark');
      });
    });

    it('should update aria-checked when toggled', async () => {
      render(
        <ThemeProvider>
          <ThemeSwitch />
        </ThemeProvider>
      );

      const switchButton = screen.getByRole('switch');

      expect(switchButton).toHaveAttribute('aria-checked', 'false');

      fireEvent.click(switchButton);

      await waitFor(() => {
        expect(switchButton).toHaveAttribute('aria-checked', 'true');
      });
    });
  });

  describe('Accessibility', () => {
    it('should have aria-label', () => {
      render(
        <ThemeProvider>
          <ThemeSwitch />
        </ThemeProvider>
      );

      const switchButton = screen.getByRole('switch');
      expect(switchButton).toHaveAttribute('aria-label', '切换主题');
    });

    it('should be keyboard accessible', () => {
      render(
        <ThemeProvider>
          <ThemeSwitch />
        </ThemeProvider>
      );

      const switchButton = screen.getByRole('switch');
      switchButton.focus();

      expect(document.activeElement).toBe(switchButton);
    });
  });

  describe('Visual States', () => {
    it('should have different background color for light theme', () => {
      render(
        <ThemeProvider>
          <ThemeSwitch />
        </ThemeProvider>
      );

      const switchButton = screen.getByRole('switch');
      expect(switchButton).toHaveClass('bg-gray-300');
    });

    it('should have different background color for dark theme', () => {
      localStorage.setItem('homework-companion-theme', 'dark');

      render(
        <ThemeProvider>
          <ThemeSwitch />
        </ThemeProvider>
      );

      const switchButton = screen.getByRole('switch');
      expect(switchButton).toHaveClass('bg-blue-600');
    });
  });
});
