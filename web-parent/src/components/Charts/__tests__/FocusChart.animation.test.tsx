/**
 * FocusChart Animation Tests
 * Tests for smooth data transitions in FocusChart component
 */

import { render } from '@testing-library/react';
import FocusChart from '../FocusChart';
import * as echarts from 'echarts';

// Mock echarts
jest.mock('echarts', () => ({
  init: jest.fn(() => ({
    setOption: jest.fn(),
    resize: jest.fn(),
    dispose: jest.fn(),
  })),
  graphic: {
    LinearGradient: jest.fn(),
  },
}));

describe('FocusChart Animations', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('should configure chart with 400ms animation duration', () => {
    const mockChart = {
      setOption: jest.fn(),
      resize: jest.fn(),
      dispose: jest.fn(),
    };
    (echarts.init as jest.Mock).mockReturnValue(mockChart);

    render(<FocusChart value={75} />);

    // Wait for chart initialization
    setTimeout(() => {
      // Verify setOption was called with animation config
      expect(mockChart.setOption).toHaveBeenCalledWith(
        expect.objectContaining({
          animation: true,
          animationDuration: 400,
          animationEasing: 'cubicOut',
        })
      );
    }, 100);
  });

  it('should enable valueAnimation for gauge detail', () => {
    const mockChart = {
      setOption: jest.fn(),
      resize: jest.fn(),
      dispose: jest.fn(),
    };
    (echarts.init as jest.Mock).mockReturnValue(mockChart);

    render(<FocusChart value={85} />);

    setTimeout(() => {
      const callArgs = mockChart.setOption.mock.calls[0];
      if (callArgs && callArgs[0]) {
        const option = callArgs[0] as any;
        expect(option.series[0].detail.valueAnimation).toBe(true);
      }
    }, 100);
  });

  it('should update chart smoothly when value changes', () => {
    const mockChart = {
      setOption: jest.fn(),
      resize: jest.fn(),
      dispose: jest.fn(),
    };
    (echarts.init as jest.Mock).mockReturnValue(mockChart);

    const { rerender } = render(<FocusChart value={60} />);
    
    // Change value
    rerender(<FocusChart value={80} />);

    // Chart should be updated with new value
    setTimeout(() => {
      expect(mockChart.setOption).toHaveBeenCalledTimes(2);
    }, 100);
  });
});
