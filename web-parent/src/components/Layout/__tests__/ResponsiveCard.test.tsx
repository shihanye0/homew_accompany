/**
 * Unit tests for ResponsiveCard component
 * Tests responsive card layouts and mobile/desktop adaptations
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { ResponsiveCard, StatCard, InfoCard } from '../ResponsiveCard';

// Mock useResponsive hook
vi.mock('@/hooks/useResponsive', () => ({
  useResponsive: vi.fn(),
}));

// Mock framer-motion
vi.mock('framer-motion', () => ({
  motion: {
    div: ({ children, className, onClick, whileHover, variants, ...props }: any) => (
      <div className={className} onClick={onClick} {...props}>
        {children}
      </div>
    ),
  },
}));

// Mock motion config
vi.mock('@/config/motion', () => ({
  cardStaggerVariants: {},
}));

import { useResponsive } from '@/hooks/useResponsive';

describe('ResponsiveCard', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Mobile Layout', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: true,
        isTablet: false,
        isDesktop: false,
        breakpoint: 'mobile',
      });
    });

    it('should apply mobile padding (p-3)', () => {
      const { container } = render(
        <ResponsiveCard>
          <div>Content</div>
        </ResponsiveCard>
      );

      const card = container.firstChild as HTMLElement;
      expect(card).toHaveClass('p-3');
      expect(card).not.toHaveClass('p-4');
    });

    it('should render children on mobile', () => {
      render(
        <ResponsiveCard>
          <div>Mobile Content</div>
        </ResponsiveCard>
      );

      expect(screen.getByText('Mobile Content')).toBeInTheDocument();
    });
  });

  describe('Desktop Layout', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isTablet: false,
        isDesktop: true,
        breakpoint: 'desktop',
      });
    });

    it('should apply desktop padding (p-4)', () => {
      const { container } = render(
        <ResponsiveCard>
          <div>Content</div>
        </ResponsiveCard>
      );

      const card = container.firstChild as HTMLElement;
      expect(card).toHaveClass('p-4');
      expect(card).not.toHaveClass('p-3');
    });

    it('should render children on desktop', () => {
      render(
        <ResponsiveCard>
          <div>Desktop Content</div>
        </ResponsiveCard>
      );

      expect(screen.getByText('Desktop Content')).toBeInTheDocument();
    });
  });

  describe('Base Styles', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isDesktop: true,
        breakpoint: 'desktop',
      });
    });

    it('should apply base card styles', () => {
      const { container } = render(
        <ResponsiveCard>
          <div>Content</div>
        </ResponsiveCard>
      );

      const card = container.firstChild as HTMLElement;
      expect(card).toHaveClass(
        'bg-white',
        'rounded-lg',
        'shadow-sm',
        'border',
        'border-gray-200'
      );
    });

    it('should apply custom className', () => {
      const { container } = render(
        <ResponsiveCard className="custom-card">
          <div>Content</div>
        </ResponsiveCard>
      );

      const card = container.firstChild as HTMLElement;
      expect(card).toHaveClass('custom-card');
    });
  });

  describe('Hoverable Behavior', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        isDesktop: true,
        breakpoint: 'desktop',
      });
    });

    it('should apply hover styles when hoverable=true', () => {
      const { container } = render(
        <ResponsiveCard hoverable>
          <div>Content</div>
        </ResponsiveCard>
      );

      const card = container.firstChild as HTMLElement;
      expect(card).toHaveClass('cursor-pointer', 'transition-shadow', 'hover:shadow-md');
    });

    it('should not apply hover styles when hoverable=false', () => {
      const { container } = render(
        <ResponsiveCard hoverable={false}>
          <div>Content</div>
        </ResponsiveCard>
      );

      const card = container.firstChild as HTMLElement;
      expect(card).not.toHaveClass('cursor-pointer');
    });

    it('should call onClick when clicked and hoverable', () => {
      const handleClick = vi.fn();
      const { container } = render(
        <ResponsiveCard hoverable onClick={handleClick}>
          <div>Content</div>
        </ResponsiveCard>
      );

      const card = container.firstChild as HTMLElement;
      fireEvent.click(card);

      expect(handleClick).toHaveBeenCalledTimes(1);
    });

    it('should call onClick even when not hoverable', () => {
      const handleClick = vi.fn();
      const { container } = render(
        <ResponsiveCard onClick={handleClick}>
          <div>Content</div>
        </ResponsiveCard>
      );

      const card = container.firstChild as HTMLElement;
      fireEvent.click(card);

      expect(handleClick).toHaveBeenCalledTimes(1);
    });
  });
});

describe('StatCard', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Mobile Layout', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: true,
        breakpoint: 'mobile',
      });
    });

    it('should render title and value on mobile', () => {
      render(<StatCard title="学习时长" value="2小时" />);

      expect(screen.getByText('学习时长')).toBeInTheDocument();
      expect(screen.getByText('2小时')).toBeInTheDocument();
    });

    it('should apply mobile text sizes', () => {
      render(<StatCard title="学习时长" value="2小时" />);

      const title = screen.getByText('学习时长');
      const value = screen.getByText('2小时');

      expect(title).toHaveClass('text-xs');
      expect(value).toHaveClass('text-xl');
    });

    it('should render icon with mobile size', () => {
      const icon = <span data-testid="icon">📚</span>;
      render(<StatCard title="学习时长" value="2小时" icon={icon} />);

      const iconElement = screen.getByTestId('icon').parentElement;
      expect(iconElement).toHaveClass('text-2xl');
    });
  });

  describe('Desktop Layout', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        breakpoint: 'desktop',
      });
    });

    it('should render title and value on desktop', () => {
      render(<StatCard title="学习时长" value="2小时" />);

      expect(screen.getByText('学习时长')).toBeInTheDocument();
      expect(screen.getByText('2小时')).toBeInTheDocument();
    });

    it('should apply desktop text sizes', () => {
      render(<StatCard title="学习时长" value="2小时" />);

      const title = screen.getByText('学习时长');
      const value = screen.getByText('2小时');

      expect(title).toHaveClass('text-sm');
      expect(value).toHaveClass('text-2xl');
    });

    it('should render icon with desktop size', () => {
      const icon = <span data-testid="icon">📚</span>;
      render(<StatCard title="学习时长" value="2小时" icon={icon} />);

      const iconElement = screen.getByTestId('icon').parentElement;
      expect(iconElement).toHaveClass('text-3xl');
    });
  });

  describe('Trend Display', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        breakpoint: 'desktop',
      });
    });

    it('should display positive trend', () => {
      render(
        <StatCard
          title="专注度"
          value="85%"
          trend={{ value: 5, isPositive: true }}
        />
      );

      const trend = screen.getByText(/↑.*5%/);
      expect(trend).toBeInTheDocument();
      expect(trend).toHaveClass('text-green-600');
    });

    it('should display negative trend', () => {
      render(
        <StatCard
          title="专注度"
          value="75%"
          trend={{ value: 10, isPositive: false }}
        />
      );

      const trend = screen.getByText(/↓.*10%/);
      expect(trend).toBeInTheDocument();
      expect(trend).toHaveClass('text-red-600');
    });

    it('should not display trend when not provided', () => {
      render(<StatCard title="专注度" value="85%" />);

      expect(screen.queryByText(/↑/)).not.toBeInTheDocument();
      expect(screen.queryByText(/↓/)).not.toBeInTheDocument();
    });

    it('should handle zero trend value', () => {
      render(
        <StatCard
          title="专注度"
          value="85%"
          trend={{ value: 0, isPositive: true }}
        />
      );

      const trend = screen.getByText(/↑.*0%/);
      expect(trend).toBeInTheDocument();
    });
  });

  describe('Icon Display', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        breakpoint: 'desktop',
      });
    });

    it('should render icon when provided', () => {
      const icon = <span data-testid="custom-icon">🎯</span>;
      render(<StatCard title="目标" value="100%" icon={icon} />);

      expect(screen.getByTestId('custom-icon')).toBeInTheDocument();
    });

    it('should not render icon container when icon not provided', () => {
      const { container } = render(<StatCard title="目标" value="100%" />);

      const iconContainer = container.querySelector('.text-primary');
      expect(iconContainer).not.toBeInTheDocument();
    });
  });

  describe('Value Types', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        breakpoint: 'desktop',
      });
    });

    it('should render string value', () => {
      render(<StatCard title="状态" value="学习中" />);
      expect(screen.getByText('学习中')).toBeInTheDocument();
    });

    it('should render number value', () => {
      render(<StatCard title="次数" value={42} />);
      expect(screen.getByText('42')).toBeInTheDocument();
    });
  });
});

describe('InfoCard', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Mobile Layout', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: true,
        breakpoint: 'mobile',
      });
    });

    it('should render title and children on mobile', () => {
      render(
        <InfoCard title="学习建议">
          <p>保持良好的坐姿</p>
        </InfoCard>
      );

      expect(screen.getByText('学习建议')).toBeInTheDocument();
      expect(screen.getByText('保持良好的坐姿')).toBeInTheDocument();
    });

    it('should apply mobile text sizes', () => {
      render(
        <InfoCard title="学习建议">
          <p>保持良好的坐姿</p>
        </InfoCard>
      );

      const title = screen.getByText('学习建议');
      const content = screen.getByText('保持良好的坐姿');

      expect(title).toHaveClass('text-base');
      expect(content).toHaveClass('text-sm');
    });
  });

  describe('Desktop Layout', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        breakpoint: 'desktop',
      });
    });

    it('should render title and children on desktop', () => {
      render(
        <InfoCard title="学习建议">
          <p>保持良好的坐姿</p>
        </InfoCard>
      );

      expect(screen.getByText('学习建议')).toBeInTheDocument();
      expect(screen.getByText('保持良好的坐姿')).toBeInTheDocument();
    });

    it('should apply desktop text sizes', () => {
      render(
        <InfoCard title="学习建议">
          <p>保持良好的坐姿</p>
        </InfoCard>
      );

      const title = screen.getByText('学习建议');
      const content = screen.getByText('保持良好的坐姿');

      expect(title).toHaveClass('text-lg');
      expect(content).toHaveClass('text-base');
    });
  });

  describe('Actions', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        breakpoint: 'desktop',
      });
    });

    it('should render actions when provided', () => {
      const actions = <button data-testid="action-btn">查看更多</button>;
      render(
        <InfoCard title="学习建议" actions={actions}>
          <p>内容</p>
        </InfoCard>
      );

      expect(screen.getByTestId('action-btn')).toBeInTheDocument();
    });

    it('should not render actions container when not provided', () => {
      const { container } = render(
        <InfoCard title="学习建议">
          <p>内容</p>
        </InfoCard>
      );

      // Check that there's no extra div for actions
      const title = screen.getByText('学习建议');
      const titleContainer = title.parentElement;
      expect(titleContainer?.children.length).toBe(1); // Only title, no actions
    });
  });

  describe('Custom Styling', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        breakpoint: 'desktop',
      });
    });

    it('should apply custom className', () => {
      const { container } = render(
        <InfoCard title="标题" className="custom-info-card">
          <p>内容</p>
        </InfoCard>
      );

      // The ResponsiveCard wrapper should have the custom class
      const card = container.firstChild as HTMLElement;
      expect(card).toHaveClass('custom-info-card');
    });
  });

  describe('Content Rendering', () => {
    beforeEach(() => {
      (useResponsive as any).mockReturnValue({
        isMobile: false,
        breakpoint: 'desktop',
      });
    });

    it('should render complex children', () => {
      render(
        <InfoCard title="详细信息">
          <div>
            <p>第一段</p>
            <p>第二段</p>
            <ul>
              <li>项目1</li>
              <li>项目2</li>
            </ul>
          </div>
        </InfoCard>
      );

      expect(screen.getByText('第一段')).toBeInTheDocument();
      expect(screen.getByText('第二段')).toBeInTheDocument();
      expect(screen.getByText('项目1')).toBeInTheDocument();
      expect(screen.getByText('项目2')).toBeInTheDocument();
    });
  });
});
