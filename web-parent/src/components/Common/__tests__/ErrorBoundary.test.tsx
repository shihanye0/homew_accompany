import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import ErrorBoundary from '../ErrorBoundary';

// Component that throws an error for testing
const ThrowError: React.FC<{ shouldThrow?: boolean }> = ({ shouldThrow = true }) => {
  if (shouldThrow) {
    throw new Error('Test error');
  }
  return <div>Normal content</div>;
};

describe('ErrorBoundary Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    // Suppress console.error for cleaner test output
    vi.spyOn(console, 'error').mockImplementation(() => {});
  });

  describe('Normal Operation', () => {
    it('should render children when no error occurs', () => {
      render(
        <ErrorBoundary>
          <div>Test content</div>
        </ErrorBoundary>
      );
      
      expect(screen.getByText('Test content')).toBeInTheDocument();
    });

    it('should not show error UI when children render successfully', () => {
      render(
        <ErrorBoundary>
          <ThrowError shouldThrow={false} />
        </ErrorBoundary>
      );
      
      expect(screen.getByText('Normal content')).toBeInTheDocument();
      expect(screen.queryByText('页面出错了')).not.toBeInTheDocument();
    });
  });

  describe('Error Catching', () => {
    it('should catch errors from child components', () => {
      render(
        <ErrorBoundary>
          <ThrowError />
        </ErrorBoundary>
      );
      
      expect(screen.getByText('页面出错了')).toBeInTheDocument();
    });

    it('should display error message', () => {
      render(
        <ErrorBoundary>
          <ThrowError />
        </ErrorBoundary>
      );
      
      expect(screen.getByText(/抱歉，页面遇到了一个错误/)).toBeInTheDocument();
    });

    it('should log error to console', () => {
      const consoleErrorSpy = vi.spyOn(console, 'error');
      
      render(
        <ErrorBoundary>
          <ThrowError />
        </ErrorBoundary>
      );
      
      expect(consoleErrorSpy).toHaveBeenCalled();
    });
  });

  describe('Error Details', () => {
    it('should not show error details by default', () => {
      render(
        <ErrorBoundary>
          <ThrowError />
        </ErrorBoundary>
      );
      
      expect(screen.queryByText('错误详情：')).not.toBeInTheDocument();
    });

    it('should show error details when showDetails is true', () => {
      render(
        <ErrorBoundary showDetails={true}>
          <ThrowError />
        </ErrorBoundary>
      );
      
      expect(screen.getByText('错误详情：')).toBeInTheDocument();
      expect(screen.getByText(/Test error/)).toBeInTheDocument();
    });

    it('should show stack trace in details', () => {
      render(
        <ErrorBoundary showDetails={true}>
          <ThrowError />
        </ErrorBoundary>
      );
      
      expect(screen.getByText('查看堆栈信息')).toBeInTheDocument();
    });
  });

  describe('Reset Functionality', () => {
    it('should show reset button', () => {
      render(
        <ErrorBoundary>
          <ThrowError />
        </ErrorBoundary>
      );
      
      expect(screen.getByRole('button', { name: /重新加载/ })).toBeInTheDocument();
    });

    it('should call onReset when reset button is clicked', () => {
      const onReset = vi.fn();
      
      render(
        <ErrorBoundary onReset={onReset}>
          <ThrowError />
        </ErrorBoundary>
      );
      
      const resetButton = screen.getByRole('button', { name: /重新加载/ });
      fireEvent.click(resetButton);
      
      expect(onReset).toHaveBeenCalledTimes(1);
    });

    it('should reset error state when reset button is clicked', () => {
      let shouldThrow = true;
      const TestComponent = () => <ThrowError shouldThrow={shouldThrow} />;
      
      const { rerender } = render(
        <ErrorBoundary>
          <TestComponent />
        </ErrorBoundary>
      );
      
      // Error should be shown
      expect(screen.getByText('页面出错了')).toBeInTheDocument();
      
      // Fix the error
      shouldThrow = false;
      
      // Click reset
      const resetButton = screen.getByRole('button', { name: /重新加载/ });
      fireEvent.click(resetButton);
      
      // Rerender with fixed component
      rerender(
        <ErrorBoundary>
          <ThrowError shouldThrow={false} />
        </ErrorBoundary>
      );
      
      // Normal content should be shown
      expect(screen.getByText('Normal content')).toBeInTheDocument();
    });
  });

  describe('Home Navigation', () => {
    it('should show home button', () => {
      render(
        <ErrorBoundary>
          <ThrowError />
        </ErrorBoundary>
      );
      
      expect(screen.getByRole('button', { name: /返回首页/ })).toBeInTheDocument();
    });

    it('should navigate to home when home button is clicked', () => {
      // Mock window.location.href
      delete (window as any).location;
      window.location = { href: '' } as any;
      
      render(
        <ErrorBoundary>
          <ThrowError />
        </ErrorBoundary>
      );
      
      const homeButton = screen.getByRole('button', { name: /返回首页/ });
      fireEvent.click(homeButton);
      
      expect(window.location.href).toBe('/');
    });
  });

  describe('Custom Fallback', () => {
    it('should render custom fallback when provided', () => {
      const customFallback = <div>Custom error UI</div>;
      
      render(
        <ErrorBoundary fallback={customFallback}>
          <ThrowError />
        </ErrorBoundary>
      );
      
      expect(screen.getByText('Custom error UI')).toBeInTheDocument();
      expect(screen.queryByText('页面出错了')).not.toBeInTheDocument();
    });

    it('should use default fallback when custom fallback is not provided', () => {
      render(
        <ErrorBoundary>
          <ThrowError />
        </ErrorBoundary>
      );
      
      expect(screen.getByText('页面出错了')).toBeInTheDocument();
    });
  });

  describe('Animation Behavior', () => {
    it('should render with motion components', () => {
      const { container } = render(
        <ErrorBoundary>
          <ThrowError />
        </ErrorBoundary>
      );
      
      // Check that motion.div elements are present
      const motionDivs = container.querySelectorAll('[style*="transform"]');
      expect(motionDivs.length).toBeGreaterThan(0);
    });

    it('should apply fade-in animation to error UI', () => {
      const { container } = render(
        <ErrorBoundary>
          <ThrowError />
        </ErrorBoundary>
      );
      
      // The error UI should be wrapped in a motion.div
      const motionDiv = container.querySelector('div[style*="opacity"]');
      expect(motionDiv).toBeInTheDocument();
    });
  });

  describe('Accessibility', () => {
    it('should have proper ARIA roles for buttons', () => {
      render(
        <ErrorBoundary>
          <ThrowError />
        </ErrorBoundary>
      );
      
      const resetButton = screen.getByRole('button', { name: /重新加载/ });
      const homeButton = screen.getByRole('button', { name: /返回首页/ });
      
      expect(resetButton).toBeInTheDocument();
      expect(homeButton).toBeInTheDocument();
    });

    it('should be keyboard accessible', () => {
      render(
        <ErrorBoundary>
          <ThrowError />
        </ErrorBoundary>
      );
      
      const resetButton = screen.getByRole('button', { name: /重新加载/ });
      resetButton.focus();
      
      expect(resetButton).toHaveFocus();
    });
  });

  describe('Multiple Errors', () => {
    it('should handle multiple errors in sequence', () => {
      let errorCount = 0;
      const MultiErrorComponent = () => {
        errorCount++;
        throw new Error(`Error ${errorCount}`);
      };
      
      const { rerender } = render(
        <ErrorBoundary showDetails={true}>
          <MultiErrorComponent />
        </ErrorBoundary>
      );
      
      expect(screen.getByText(/Error 1/)).toBeInTheDocument();
      
      // Reset and trigger another error
      const resetButton = screen.getByRole('button', { name: /重新加载/ });
      fireEvent.click(resetButton);
      
      rerender(
        <ErrorBoundary showDetails={true}>
          <MultiErrorComponent />
        </ErrorBoundary>
      );
      
      expect(screen.getByText(/Error 2/)).toBeInTheDocument();
    });
  });

  describe('Edge Cases', () => {
    it('should handle errors with no message', () => {
      const NoMessageError = () => {
        throw new Error();
      };
      
      render(
        <ErrorBoundary showDetails={true}>
          <NoMessageError />
        </ErrorBoundary>
      );
      
      expect(screen.getByText('页面出错了')).toBeInTheDocument();
    });

    it('should handle errors with very long messages', () => {
      const LongMessageError = () => {
        throw new Error('A'.repeat(1000));
      };
      
      render(
        <ErrorBoundary showDetails={true}>
          <LongMessageError />
        </ErrorBoundary>
      );
      
      expect(screen.getByText('页面出错了')).toBeInTheDocument();
      expect(screen.getByText(/A{10,}/)).toBeInTheDocument();
    });

    it('should handle nested error boundaries', () => {
      render(
        <ErrorBoundary>
          <ErrorBoundary>
            <ThrowError />
          </ErrorBoundary>
        </ErrorBoundary>
      );
      
      // Inner boundary should catch the error
      expect(screen.getByText('页面出错了')).toBeInTheDocument();
    });
  });
});
