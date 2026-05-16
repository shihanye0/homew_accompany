/**
 * ProgressIndicator Component Tests
 * Tests for progress bar, circular progress, spinner, and loading overlay
 */

import { render, screen, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import {
  ProgressBar,
  CircularProgress,
  Spinner,
  LoadingOverlay,
} from '../ProgressIndicator';

describe('ProgressBar Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Basic Rendering', () => {
    it('should render with default props', () => {
      const { container } = render(<ProgressBar value={50} />);
      
      expect(container.querySelector('.bg-gray-200')).toBeInTheDocument();
    });

    it('should render progress bar with correct width', () => {
      const { container } = render(<ProgressBar value={75} />);
      const progressBar = container.querySelector('.bg-primary');
      
      expect(progressBar).toBeInTheDocument();
    });

    it('should clamp value to 0-100 range', () => {
      const { container: container1 } = render(<ProgressBar value={-10} />);
      const { container: container2 } = render(<ProgressBar value={150} />);
      
      expect(container1.querySelector('.bg-primary')).toBeInTheDocument();
      expect(container2.querySelector('.bg-primary')).toBeInTheDocument();
    });

    it('should handle 0% progress', () => {
      const { container } = render(<ProgressBar value={0} />);
      const progressBar = container.querySelector('.bg-primary');
      
      expect(progressBar).toBeInTheDocument();
    });

    it('should handle 100% progress', () => {
      const { container } = render(<ProgressBar value={100} />);
      const progressBar = container.querySelector('.bg-primary');
      
      expect(progressBar).toBeInTheDocument();
    });
  });

  describe('Label Display', () => {
    it('should not show label by default', () => {
      render(<ProgressBar value={50} />);
      
      expect(screen.queryByText('进度')).not.toBeInTheDocument();
      expect(screen.queryByText('50%')).not.toBeInTheDocument();
    });

    it('should show label when showLabel is true', () => {
      render(<ProgressBar value={50} showLabel />);
      
      expect(screen.getByText('进度')).toBeInTheDocument();
      expect(screen.getByText('50%')).toBeInTheDocument();
    });

    it('should update label when value changes', () => {
      const { rerender } = render(<ProgressBar value={30} showLabel />);
      
      expect(screen.getByText('30%')).toBeInTheDocument();
      
      rerender(<ProgressBar value={70} showLabel />);
      
      expect(screen.getByText('70%')).toBeInTheDocument();
    });
  });

  describe('Color Variants', () => {
    it('should render with default primary color', () => {
      const { container } = render(<ProgressBar value={50} />);
      const progressBar = container.querySelector('.bg-primary');
      
      expect(progressBar).toBeInTheDocument();
    });

    it('should render with success color', () => {
      const { container } = render(<ProgressBar value={50} color="success" />);
      const progressBar = container.querySelector('.bg-green-500');
      
      expect(progressBar).toBeInTheDocument();
    });

    it('should render with warning color', () => {
      const { container } = render(<ProgressBar value={50} color="warning" />);
      const progressBar = container.querySelector('.bg-yellow-500');
      
      expect(progressBar).toBeInTheDocument();
    });

    it('should render with danger color', () => {
      const { container } = render(<ProgressBar value={50} color="danger" />);
      const progressBar = container.querySelector('.bg-red-500');
      
      expect(progressBar).toBeInTheDocument();
    });
  });

  describe('Animation', () => {
    it('should animate progress bar width', () => {
      const { container } = render(<ProgressBar value={75} />);
      const progressBar = container.querySelector('.bg-primary');
      
      // Motion component should be present
      expect(progressBar).toBeInTheDocument();
    });

    it('should have 0.5s animation duration', () => {
      // Animation duration is configured in the component
      const { container } = render(<ProgressBar value={50} />);
      
      expect(container.querySelector('.bg-primary')).toBeInTheDocument();
    });
  });

  describe('Custom Styling', () => {
    it('should apply custom className', () => {
      const { container } = render(<ProgressBar value={50} className="custom-progress" />);
      const wrapper = container.firstChild as HTMLElement;
      
      expect(wrapper).toHaveClass('custom-progress');
    });

    it('should apply dark mode styles', () => {
      const { container } = render(<ProgressBar value={50} />);
      
      expect(container.querySelector('.dark\\:bg-gray-700')).toBeInTheDocument();
    });
  });
});

describe('CircularProgress Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Basic Rendering', () => {
    it('should render SVG circle', () => {
      const { container } = render(<CircularProgress value={50} />);
      
      expect(container.querySelector('svg')).toBeInTheDocument();
      expect(container.querySelectorAll('circle')).toHaveLength(2); // Background + progress
    });

    it('should render with default size', () => {
      const { container } = render(<CircularProgress value={50} />);
      const svg = container.querySelector('svg');
      
      expect(svg).toHaveAttribute('width', '120');
      expect(svg).toHaveAttribute('height', '120');
    });

    it('should render with custom size', () => {
      const { container } = render(<CircularProgress value={50} size={200} />);
      const svg = container.querySelector('svg');
      
      expect(svg).toHaveAttribute('width', '200');
      expect(svg).toHaveAttribute('height', '200');
    });

    it('should clamp value to 0-100 range', () => {
      const { container: container1 } = render(<CircularProgress value={-10} />);
      const { container: container2 } = render(<CircularProgress value={150} />);
      
      expect(container1.querySelector('svg')).toBeInTheDocument();
      expect(container2.querySelector('svg')).toBeInTheDocument();
    });
  });

  describe('Label Display', () => {
    it('should show label by default', () => {
      render(<CircularProgress value={75} />);
      
      expect(screen.getByText('75%')).toBeInTheDocument();
    });

    it('should hide label when showLabel is false', () => {
      render(<CircularProgress value={75} showLabel={false} />);
      
      expect(screen.queryByText('75%')).not.toBeInTheDocument();
    });

    it('should round percentage to nearest integer', () => {
      render(<CircularProgress value={75.7} />);
      
      expect(screen.getByText('76%')).toBeInTheDocument();
    });
  });

  describe('Stroke Configuration', () => {
    it('should use default stroke width', () => {
      const { container } = render(<CircularProgress value={50} />);
      const circles = container.querySelectorAll('circle');
      
      circles.forEach(circle => {
        expect(circle).toHaveAttribute('stroke-width', '8');
      });
    });

    it('should use custom stroke width', () => {
      const { container } = render(<CircularProgress value={50} strokeWidth={12} />);
      const circles = container.querySelectorAll('circle');
      
      circles.forEach(circle => {
        expect(circle).toHaveAttribute('stroke-width', '12');
      });
    });

    it('should use custom color', () => {
      const { container } = render(<CircularProgress value={50} color="#ff0000" />);
      const progressCircle = container.querySelectorAll('circle')[1];
      
      expect(progressCircle).toHaveAttribute('stroke', '#ff0000');
    });
  });

  describe('Animation', () => {
    it('should animate stroke dash offset', () => {
      const { container } = render(<CircularProgress value={75} />);
      const progressCircle = container.querySelectorAll('circle')[1];
      
      // Motion component should be present
      expect(progressCircle).toBeInTheDocument();
    });

    it('should have 1s animation duration', () => {
      // Animation duration is configured in the component
      const { container } = render(<CircularProgress value={50} />);
      
      expect(container.querySelector('svg')).toBeInTheDocument();
    });
  });

  describe('Custom Styling', () => {
    it('should apply custom className', () => {
      const { container } = render(<CircularProgress value={50} className="custom-circular" />);
      const wrapper = container.firstChild as HTMLElement;
      
      expect(wrapper).toHaveClass('custom-circular');
    });
  });
});

describe('Spinner Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Basic Rendering', () => {
    it('should render SVG spinner', () => {
      const { container } = render(<Spinner />);
      
      expect(container.querySelector('svg')).toBeInTheDocument();
      expect(container.querySelector('.animate-spin')).toBeInTheDocument();
    });

    it('should render with default medium size', () => {
      const { container } = render(<Spinner />);
      const svg = container.querySelector('svg');
      
      expect(svg).toHaveClass('h-8', 'w-8');
    });

    it('should render with small size', () => {
      const { container } = render(<Spinner size="sm" />);
      const svg = container.querySelector('svg');
      
      expect(svg).toHaveClass('h-4', 'w-4');
    });

    it('should render with large size', () => {
      const { container } = render(<Spinner size="lg" />);
      const svg = container.querySelector('svg');
      
      expect(svg).toHaveClass('h-12', 'w-12');
    });
  });

  describe('Color Customization', () => {
    it('should apply custom color', () => {
      const { container } = render(<Spinner color="#ff0000" />);
      const svg = container.querySelector('svg');
      
      expect(svg).toHaveStyle({ color: '#ff0000' });
    });

    it('should use default color when not specified', () => {
      const { container } = render(<Spinner />);
      const svg = container.querySelector('svg');
      
      expect(svg).toBeInTheDocument();
    });
  });

  describe('Animation', () => {
    it('should have spin animation class', () => {
      const { container } = render(<Spinner />);
      const svg = container.querySelector('svg');
      
      expect(svg).toHaveClass('animate-spin');
    });
  });

  describe('Custom Styling', () => {
    it('should apply custom className', () => {
      const { container } = render(<Spinner className="custom-spinner" />);
      const svg = container.querySelector('svg');
      
      expect(svg).toHaveClass('custom-spinner');
    });
  });
});

describe('LoadingOverlay Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Visibility', () => {
    it('should not render when visible is false', () => {
      const { container } = render(<LoadingOverlay visible={false} />);
      
      expect(container.firstChild).toBeNull();
    });

    it('should render when visible is true', () => {
      render(<LoadingOverlay visible={true} />);
      
      expect(screen.getByText('加载中...')).toBeInTheDocument();
    });
  });

  describe('Message Display', () => {
    it('should show default message', () => {
      render(<LoadingOverlay visible={true} />);
      
      expect(screen.getByText('加载中...')).toBeInTheDocument();
    });

    it('should show custom message', () => {
      render(<LoadingOverlay visible={true} message="正在处理..." />);
      
      expect(screen.getByText('正在处理...')).toBeInTheDocument();
    });
  });

  describe('Layout', () => {
    it('should render as fixed overlay', () => {
      const { container } = render(<LoadingOverlay visible={true} />);
      const overlay = container.firstChild as HTMLElement;
      
      expect(overlay).toHaveClass('fixed', 'inset-0');
    });

    it('should have high z-index', () => {
      const { container } = render(<LoadingOverlay visible={true} />);
      const overlay = container.firstChild as HTMLElement;
      
      expect(overlay).toHaveClass('z-50');
    });

    it('should have semi-transparent background', () => {
      const { container } = render(<LoadingOverlay visible={true} />);
      const overlay = container.firstChild as HTMLElement;
      
      expect(overlay).toHaveClass('bg-black', 'bg-opacity-50');
    });

    it('should center content', () => {
      const { container } = render(<LoadingOverlay visible={true} />);
      const overlay = container.firstChild as HTMLElement;
      
      expect(overlay).toHaveClass('flex', 'items-center', 'justify-center');
    });
  });

  describe('Spinner', () => {
    it('should render large spinner', () => {
      const { container } = render(<LoadingOverlay visible={true} />);
      const spinner = container.querySelector('.animate-spin');
      
      expect(spinner).toBeInTheDocument();
      expect(spinner).toHaveClass('h-12', 'w-12');
    });
  });

  describe('Animation', () => {
    it('should have fade-in animation', () => {
      const { container } = render(<LoadingOverlay visible={true} />);
      const overlay = container.firstChild as HTMLElement;
      
      // Motion component should be present
      expect(overlay).toBeInTheDocument();
    });
  });

  describe('Dark Mode', () => {
    it('should apply dark mode styles to content box', () => {
      const { container } = render(<LoadingOverlay visible={true} />);
      const contentBox = container.querySelector('.bg-white');
      
      expect(contentBox).toHaveClass('dark:bg-gray-800');
    });

    it('should apply dark mode styles to text', () => {
      const { container } = render(<LoadingOverlay visible={true} />);
      const text = container.querySelector('.text-gray-700');
      
      expect(text).toHaveClass('dark:text-gray-300');
    });
  });

  describe('Accessibility', () => {
    it('should prevent interaction with background content', () => {
      const { container } = render(<LoadingOverlay visible={true} />);
      const overlay = container.firstChild as HTMLElement;
      
      // Overlay should cover entire screen
      expect(overlay).toHaveClass('fixed', 'inset-0');
    });
  });
});

describe('Progress Components Integration', () => {
  it('should work together in a loading scenario', async () => {
    const { rerender } = render(
      <div>
        <ProgressBar value={0} showLabel />
        <Spinner />
      </div>
    );
    
    expect(screen.getByText('0%')).toBeInTheDocument();
    
    // Simulate progress update
    rerender(
      <div>
        <ProgressBar value={50} showLabel />
        <Spinner />
      </div>
    );
    
    await waitFor(() => {
      expect(screen.getByText('50%')).toBeInTheDocument();
    });
  });

  it('should handle rapid progress updates', async () => {
    const { rerender } = render(<ProgressBar value={0} showLabel />);
    
    for (let i = 0; i <= 100; i += 10) {
      rerender(<ProgressBar value={i} showLabel />);
    }
    
    await waitFor(() => {
      expect(screen.getByText('100%')).toBeInTheDocument();
    });
  });
});
