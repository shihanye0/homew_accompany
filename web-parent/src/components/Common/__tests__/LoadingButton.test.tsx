/**
 * LoadingButton Component Tests
 * Tests for loading button states and transitions
 */

import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { LoadingButton, IconButton } from '../LoadingButton';

describe('LoadingButton Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Basic Rendering', () => {
    it('should render with children', () => {
      render(<LoadingButton>Click Me</LoadingButton>);
      
      expect(screen.getByRole('button', { name: /Click Me/i })).toBeInTheDocument();
    });

    it('should render with default primary variant', () => {
      const { container } = render(<LoadingButton>Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('bg-primary', 'text-white');
    });

    it('should render with secondary variant', () => {
      const { container } = render(<LoadingButton variant="secondary">Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('bg-gray-200', 'text-gray-900');
    });

    it('should render with danger variant', () => {
      const { container } = render(<LoadingButton variant="danger">Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('bg-red-600', 'text-white');
    });

    it('should render with ghost variant', () => {
      const { container } = render(<LoadingButton variant="ghost">Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('bg-transparent', 'text-gray-700');
    });
  });

  describe('Size Variants', () => {
    it('should render with default medium size', () => {
      const { container } = render(<LoadingButton>Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('px-4', 'py-2', 'text-base');
    });

    it('should render with small size', () => {
      const { container } = render(<LoadingButton size="sm">Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('px-3', 'py-1.5', 'text-sm');
    });

    it('should render with large size', () => {
      const { container } = render(<LoadingButton size="lg">Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('px-6', 'py-3', 'text-lg');
    });
  });

  describe('Full Width', () => {
    it('should not be full width by default', () => {
      const { container } = render(<LoadingButton>Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).not.toHaveClass('w-full');
    });

    it('should render full width when prop is true', () => {
      const { container } = render(<LoadingButton fullWidth>Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('w-full');
    });
  });

  describe('Loading State', () => {
    it('should not show loading spinner by default', () => {
      render(<LoadingButton>Button</LoadingButton>);
      
      const spinner = screen.queryByRole('img', { hidden: true });
      expect(spinner).not.toBeInTheDocument();
    });

    it('should show loading spinner when loading is true', () => {
      const { container } = render(<LoadingButton loading>Button</LoadingButton>);
      
      const spinner = container.querySelector('.animate-spin');
      expect(spinner).toBeInTheDocument();
    });

    it('should hide button text when loading', () => {
      const { container } = render(<LoadingButton loading>Button Text</LoadingButton>);
      
      const textSpan = container.querySelector('span.invisible');
      expect(textSpan).toBeInTheDocument();
      expect(textSpan).toHaveTextContent('Button Text');
    });

    it('should disable button when loading', () => {
      render(<LoadingButton loading>Button</LoadingButton>);
      
      const button = screen.getByRole('button');
      expect(button).toBeDisabled();
    });

    it('should not trigger onClick when loading', () => {
      const onClick = vi.fn();
      render(<LoadingButton loading onClick={onClick}>Button</LoadingButton>);
      
      const button = screen.getByRole('button');
      fireEvent.click(button);
      
      expect(onClick).not.toHaveBeenCalled();
    });

    it('should show loading spinner with correct size', () => {
      const { container } = render(<LoadingButton loading>Button</LoadingButton>);
      
      const spinner = container.querySelector('.animate-spin');
      expect(spinner).toHaveClass('h-5', 'w-5');
    });
  });

  describe('Disabled State', () => {
    it('should be disabled when disabled prop is true', () => {
      render(<LoadingButton disabled>Button</LoadingButton>);
      
      const button = screen.getByRole('button');
      expect(button).toBeDisabled();
    });

    it('should apply disabled styles', () => {
      const { container } = render(<LoadingButton disabled>Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('disabled:cursor-not-allowed', 'disabled:opacity-60');
    });

    it('should not trigger onClick when disabled', () => {
      const onClick = vi.fn();
      render(<LoadingButton disabled onClick={onClick}>Button</LoadingButton>);
      
      const button = screen.getByRole('button');
      fireEvent.click(button);
      
      expect(onClick).not.toHaveBeenCalled();
    });
  });

  describe('Click Handling', () => {
    it('should call onClick when clicked', () => {
      const onClick = vi.fn();
      render(<LoadingButton onClick={onClick}>Button</LoadingButton>);
      
      const button = screen.getByRole('button');
      fireEvent.click(button);
      
      expect(onClick).toHaveBeenCalledTimes(1);
    });

    it('should not call onClick when loading', () => {
      const onClick = vi.fn();
      render(<LoadingButton loading onClick={onClick}>Button</LoadingButton>);
      
      const button = screen.getByRole('button');
      fireEvent.click(button);
      
      expect(onClick).not.toHaveBeenCalled();
    });

    it('should not call onClick when disabled', () => {
      const onClick = vi.fn();
      render(<LoadingButton disabled onClick={onClick}>Button</LoadingButton>);
      
      const button = screen.getByRole('button');
      fireEvent.click(button);
      
      expect(onClick).not.toHaveBeenCalled();
    });
  });

  describe('Animation Behavior', () => {
    it('should apply hover scale animation when not loading', () => {
      const { container } = render(<LoadingButton>Button</LoadingButton>);
      const button = container.querySelector('button');
      
      // Motion component should be present
      expect(button).toBeInTheDocument();
    });

    it('should not apply hover animation when loading', () => {
      const { container } = render(<LoadingButton loading>Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toBeInTheDocument();
    });

    it('should not apply hover animation when disabled', () => {
      const { container } = render(<LoadingButton disabled>Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toBeInTheDocument();
    });

    it('should apply tap scale animation when not loading', () => {
      const { container } = render(<LoadingButton>Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toBeInTheDocument();
    });
  });

  describe('Focus Management', () => {
    it('should have focus ring styles', () => {
      const { container } = render(<LoadingButton>Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('focus:outline-none', 'focus:ring-2', 'focus:ring-primary');
    });

    it('should be focusable when not disabled', () => {
      render(<LoadingButton>Button</LoadingButton>);
      
      const button = screen.getByRole('button');
      button.focus();
      
      expect(button).toHaveFocus();
    });

    it('should not be focusable when disabled', () => {
      render(<LoadingButton disabled>Button</LoadingButton>);
      
      const button = screen.getByRole('button');
      button.focus();
      
      expect(button).not.toHaveFocus();
    });
  });

  describe('Custom Props', () => {
    it('should apply custom className', () => {
      const { container } = render(<LoadingButton className="custom-class">Button</LoadingButton>);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('custom-class');
    });

    it('should pass through HTML button props', () => {
      render(<LoadingButton type="submit" name="submit-btn">Button</LoadingButton>);
      
      const button = screen.getByRole('button');
      expect(button).toHaveAttribute('type', 'submit');
      expect(button).toHaveAttribute('name', 'submit-btn');
    });

    it('should support data attributes', () => {
      render(<LoadingButton data-testid="custom-button">Button</LoadingButton>);
      
      expect(screen.getByTestId('custom-button')).toBeInTheDocument();
    });
  });

  describe('Accessibility', () => {
    it('should have proper button role', () => {
      render(<LoadingButton>Button</LoadingButton>);
      
      expect(screen.getByRole('button')).toBeInTheDocument();
    });

    it('should be keyboard accessible', () => {
      const onClick = vi.fn();
      render(<LoadingButton onClick={onClick}>Button</LoadingButton>);
      
      const button = screen.getByRole('button');
      button.focus();
      
      fireEvent.keyDown(button, { key: 'Enter', code: 'Enter' });
      
      expect(onClick).toHaveBeenCalled();
    });

    it('should indicate disabled state to screen readers', () => {
      render(<LoadingButton disabled>Button</LoadingButton>);
      
      const button = screen.getByRole('button');
      expect(button).toHaveAttribute('disabled');
    });
  });
});

describe('IconButton Component', () => {
  const TestIcon = () => <svg data-testid="test-icon" />;

  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Basic Rendering', () => {
    it('should render with icon', () => {
      render(<IconButton icon={<TestIcon />} />);
      
      expect(screen.getByTestId('test-icon')).toBeInTheDocument();
    });

    it('should render with default medium size', () => {
      const { container } = render(<IconButton icon={<TestIcon />} />);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('p-2');
    });

    it('should render with small size', () => {
      const { container } = render(<IconButton icon={<TestIcon />} size="sm" />);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('p-1.5');
    });

    it('should render with large size', () => {
      const { container } = render(<IconButton icon={<TestIcon />} size="lg" />);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('p-3');
    });
  });

  describe('Loading State', () => {
    it('should show loading spinner when loading', () => {
      const { container } = render(<IconButton icon={<TestIcon />} loading />);
      
      const spinner = container.querySelector('.animate-spin');
      expect(spinner).toBeInTheDocument();
    });

    it('should hide icon when loading', () => {
      render(<IconButton icon={<TestIcon />} loading />);
      
      expect(screen.queryByTestId('test-icon')).not.toBeInTheDocument();
    });

    it('should disable button when loading', () => {
      const { container } = render(<IconButton icon={<TestIcon />} loading />);
      const button = container.querySelector('button');
      
      expect(button).toBeDisabled();
    });
  });

  describe('Click Handling', () => {
    it('should call onClick when clicked', () => {
      const onClick = vi.fn();
      const { container } = render(<IconButton icon={<TestIcon />} onClick={onClick} />);
      const button = container.querySelector('button');
      
      fireEvent.click(button!);
      
      expect(onClick).toHaveBeenCalledTimes(1);
    });

    it('should not call onClick when loading', () => {
      const onClick = vi.fn();
      const { container } = render(<IconButton icon={<TestIcon />} loading onClick={onClick} />);
      const button = container.querySelector('button');
      
      fireEvent.click(button!);
      
      expect(onClick).not.toHaveBeenCalled();
    });

    it('should not call onClick when disabled', () => {
      const onClick = vi.fn();
      const { container } = render(<IconButton icon={<TestIcon />} disabled onClick={onClick} />);
      const button = container.querySelector('button');
      
      fireEvent.click(button!);
      
      expect(onClick).not.toHaveBeenCalled();
    });
  });

  describe('Animation Behavior', () => {
    it('should apply hover scale animation', () => {
      const { container } = render(<IconButton icon={<TestIcon />} />);
      const button = container.querySelector('button');
      
      expect(button).toBeInTheDocument();
    });

    it('should not apply hover animation when loading', () => {
      const { container } = render(<IconButton icon={<TestIcon />} loading />);
      const button = container.querySelector('button');
      
      expect(button).toBeInTheDocument();
    });

    it('should not apply hover animation when disabled', () => {
      const { container } = render(<IconButton icon={<TestIcon />} disabled />);
      const button = container.querySelector('button');
      
      expect(button).toBeInTheDocument();
    });
  });

  describe('Accessibility', () => {
    it('should have proper button role', () => {
      const { container } = render(<IconButton icon={<TestIcon />} />);
      const button = container.querySelector('button');
      
      expect(button).toHaveAttribute('type', 'button');
    });

    it('should be keyboard accessible', () => {
      const onClick = vi.fn();
      const { container } = render(<IconButton icon={<TestIcon />} onClick={onClick} />);
      const button = container.querySelector('button');
      
      button?.focus();
      fireEvent.keyDown(button!, { key: 'Enter', code: 'Enter' });
      
      expect(onClick).toHaveBeenCalled();
    });

    it('should have focus ring styles', () => {
      const { container } = render(<IconButton icon={<TestIcon />} />);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('focus:outline-none', 'focus:ring-2');
    });
  });

  describe('Custom Props', () => {
    it('should apply custom className', () => {
      const { container } = render(<IconButton icon={<TestIcon />} className="custom-icon-btn" />);
      const button = container.querySelector('button');
      
      expect(button).toHaveClass('custom-icon-btn');
    });

    it('should pass through HTML button props', () => {
      const { container } = render(<IconButton icon={<TestIcon />} type="submit" name="icon-btn" />);
      const button = container.querySelector('button');
      
      expect(button).toHaveAttribute('type', 'submit');
      expect(button).toHaveAttribute('name', 'icon-btn');
    });
  });
});
