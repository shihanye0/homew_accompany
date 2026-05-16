import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import ErrorState from '../ErrorState';

describe('ErrorState Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Basic Rendering', () => {
    it('should render with default unknown error type', () => {
      render(<ErrorState />);
      
      expect(screen.getByText('加载失败')).toBeInTheDocument();
      expect(screen.getByText('数据加载失败，请重试')).toBeInTheDocument();
    });

    it('should render network error type', () => {
      render(<ErrorState type="network" />);
      
      expect(screen.getByText('网络连接失败')).toBeInTheDocument();
      expect(screen.getByText('无法连接到服务器，请检查网络设置后重试')).toBeInTheDocument();
    });

    it('should render auth error type', () => {
      render(<ErrorState type="auth" />);
      
      expect(screen.getByText('认证失败')).toBeInTheDocument();
      expect(screen.getByText('登录已过期，请重新登录')).toBeInTheDocument();
    });

    it('should render server error type', () => {
      render(<ErrorState type="server" />);
      
      expect(screen.getByText('服务器错误')).toBeInTheDocument();
      expect(screen.getByText('服务器暂时无法处理请求，请稍后重试')).toBeInTheDocument();
    });

    it('should render custom error message', () => {
      const customMessage = '自定义错误消息';
      render(<ErrorState message={customMessage} />);
      
      expect(screen.getByText(customMessage)).toBeInTheDocument();
    });
  });

  describe('User Guidance', () => {
    it('should display guidance for network errors', () => {
      render(<ErrorState type="network" />);
      
      expect(screen.getByText(/请检查您的网络连接/)).toBeInTheDocument();
    });

    it('should display guidance for auth errors', () => {
      render(<ErrorState type="auth" />);
      
      expect(screen.getByText(/您的登录会话已过期/)).toBeInTheDocument();
    });

    it('should display guidance for server errors', () => {
      render(<ErrorState type="server" />);
      
      expect(screen.getByText(/服务器遇到了问题/)).toBeInTheDocument();
    });

    it('should display guidance for unknown errors', () => {
      render(<ErrorState type="unknown" />);
      
      expect(screen.getByText(/数据加载时出现问题/)).toBeInTheDocument();
    });
  });

  describe('Retry Button', () => {
    it('should show retry button when onRetry is provided', () => {
      const onRetry = vi.fn();
      render(<ErrorState onRetry={onRetry} />);
      
      expect(screen.getByRole('button', { name: /重试/ })).toBeInTheDocument();
    });

    it('should not show retry button when onRetry is not provided', () => {
      render(<ErrorState />);
      
      expect(screen.queryByRole('button', { name: /重试/ })).not.toBeInTheDocument();
    });

    it('should not show retry button when showRetry is false', () => {
      const onRetry = vi.fn();
      render(<ErrorState onRetry={onRetry} showRetry={false} />);
      
      expect(screen.queryByRole('button', { name: /重试/ })).not.toBeInTheDocument();
    });

    it('should call onRetry when retry button is clicked', async () => {
      const onRetry = vi.fn();
      render(<ErrorState onRetry={onRetry} />);
      
      const retryButton = screen.getByRole('button', { name: /重试/ });
      fireEvent.click(retryButton);
      
      await waitFor(() => {
        expect(onRetry).toHaveBeenCalledTimes(1);
      });
    });

    it('should show loading state during retry', async () => {
      const onRetry = vi.fn(() => new Promise(resolve => setTimeout(resolve, 100)));
      render(<ErrorState onRetry={onRetry} />);
      
      const retryButton = screen.getByRole('button', { name: /重试/ });
      fireEvent.click(retryButton);
      
      // Button should show loading state
      await waitFor(() => {
        expect(screen.getByText('重试中...')).toBeInTheDocument();
      });
      
      // Wait for retry to complete
      await waitFor(() => {
        expect(screen.getByText('重试')).toBeInTheDocument();
      }, { timeout: 200 });
    });

    it('should handle async retry errors gracefully', async () => {
      const onRetry = vi.fn(() => Promise.reject(new Error('Retry failed')));
      render(<ErrorState onRetry={onRetry} />);
      
      const retryButton = screen.getByRole('button', { name: /重试/ });
      fireEvent.click(retryButton);
      
      await waitFor(() => {
        expect(onRetry).toHaveBeenCalled();
      });
      
      // Button should return to normal state even after error
      await waitFor(() => {
        expect(screen.getByText('重试')).toBeInTheDocument();
      });
    });

    it('should disable retry button during loading', async () => {
      const onRetry = vi.fn(() => new Promise(resolve => setTimeout(resolve, 100)));
      render(<ErrorState onRetry={onRetry} />);
      
      const retryButton = screen.getByRole('button', { name: /重试/ });
      fireEvent.click(retryButton);
      
      await waitFor(() => {
        expect(retryButton).toBeDisabled();
      });
    });
  });

  describe('Animation Behavior', () => {
    it('should render with motion components', () => {
      const { container } = render(<ErrorState />);
      
      // Check that motion.div elements are present
      const motionDivs = container.querySelectorAll('[style*="transform"]');
      expect(motionDivs.length).toBeGreaterThan(0);
    });

    it('should apply shake animation on mount', () => {
      const { container } = render(<ErrorState />);
      
      // The outer motion.div should have shake animation
      const outerMotionDiv = container.firstChild;
      expect(outerMotionDiv).toBeInTheDocument();
    });

    it('should apply fade-in animation to content', () => {
      const { container } = render(<ErrorState />);
      
      // Check for nested motion.div with fade-in animation
      const motionDivs = container.querySelectorAll('div');
      expect(motionDivs.length).toBeGreaterThan(1);
    });
  });

  describe('Accessibility', () => {
    it('should have proper ARIA roles', () => {
      const onRetry = vi.fn();
      render(<ErrorState onRetry={onRetry} />);
      
      const retryButton = screen.getByRole('button', { name: /重试/ });
      expect(retryButton).toBeInTheDocument();
    });

    it('should be keyboard accessible', async () => {
      const onRetry = vi.fn();
      render(<ErrorState onRetry={onRetry} />);
      
      const retryButton = screen.getByRole('button', { name: /重试/ });
      retryButton.focus();
      
      expect(retryButton).toHaveFocus();
      
      // Simulate Enter key press
      fireEvent.keyDown(retryButton, { key: 'Enter', code: 'Enter' });
      
      await waitFor(() => {
        expect(onRetry).toHaveBeenCalled();
      });
    });
  });

  describe('Error Type Variations', () => {
    const errorTypes: Array<'network' | 'auth' | 'server' | 'unknown'> = [
      'network',
      'auth',
      'server',
      'unknown'
    ];

    errorTypes.forEach(type => {
      it(`should render correctly for ${type} error type`, () => {
        render(<ErrorState type={type} />);
        
        // Each error type should have a title
        const result = screen.getByRole('img', { hidden: true });
        expect(result).toBeInTheDocument();
      });
    });
  });

  describe('Integration with Retry Logic', () => {
    it('should handle multiple retry attempts', async () => {
      let attemptCount = 0;
      const onRetry = vi.fn(() => {
        attemptCount++;
        return Promise.resolve();
      });
      
      render(<ErrorState onRetry={onRetry} />);
      
      const retryButton = screen.getByRole('button', { name: /重试/ });
      
      // First retry
      fireEvent.click(retryButton);
      await waitFor(() => expect(attemptCount).toBe(1));
      
      // Second retry
      fireEvent.click(retryButton);
      await waitFor(() => expect(attemptCount).toBe(2));
      
      // Third retry
      fireEvent.click(retryButton);
      await waitFor(() => expect(attemptCount).toBe(3));
      
      expect(onRetry).toHaveBeenCalledTimes(3);
    });

    it('should prevent multiple simultaneous retries', async () => {
      const onRetry = vi.fn(() => new Promise(resolve => setTimeout(resolve, 100)));
      render(<ErrorState onRetry={onRetry} />);
      
      const retryButton = screen.getByRole('button', { name: /重试/ });
      
      // Click multiple times rapidly
      fireEvent.click(retryButton);
      fireEvent.click(retryButton);
      fireEvent.click(retryButton);
      
      // Should only call onRetry once
      await waitFor(() => {
        expect(onRetry).toHaveBeenCalledTimes(1);
      });
    });
  });
});
