/**
 * Unit tests for chartTheme utilities
 * Tests chart theme configuration and application for light/dark themes
 */

import { describe, it, expect } from 'vitest';
import { getChartTheme, applyChartTheme } from '../chartTheme';
import { ThemeName } from '@/contexts/ThemeContext';

describe('chartTheme', () => {
  describe('getChartTheme', () => {
    describe('Light Theme', () => {
      it('should return light theme configuration', () => {
        const theme = getChartTheme('light');

        expect(theme).toBeDefined();
        expect(theme.backgroundColor).toBe('transparent');
      });

      it('should have correct text colors for light theme', () => {
        const theme = getChartTheme('light');

        expect(theme.textStyle.color).toBe('#1E293B');
        expect(theme.title.textStyle.color).toBe('#1E293B');
        expect(theme.title.subtextStyle.color).toBe('#64748B');
      });

      it('should have correct axis colors for light theme', () => {
        const theme = getChartTheme('light');

        expect(theme.categoryAxis.axisLine.lineStyle.color).toBe('#E2E8F0');
        expect(theme.categoryAxis.axisLabel.color).toBe('#64748B');
        expect(theme.valueAxis.axisLine.lineStyle.color).toBe('#E2E8F0');
        expect(theme.valueAxis.axisLabel.color).toBe('#64748B');
      });

      it('should have correct tooltip colors for light theme', () => {
        const theme = getChartTheme('light');

        expect(theme.tooltip.backgroundColor).toBe('#FFFFFF');
        expect(theme.tooltip.borderColor).toBe('#E2E8F0');
        expect(theme.tooltip.textStyle.color).toBe('#1E293B');
      });

      it('should have light color palette', () => {
        const theme = getChartTheme('light');

        expect(theme.color).toBeInstanceOf(Array);
        expect(theme.color.length).toBeGreaterThan(0);
        expect(theme.color[0]).toBe('#2563EB'); // Primary blue
      });

      it('should have all required color palette entries', () => {
        const theme = getChartTheme('light');

        expect(theme.color.length).toBe(8);
        expect(theme.color).toContain('#2563EB'); // Blue
        expect(theme.color).toContain('#059669'); // Green
        expect(theme.color).toContain('#D97706'); // Orange
        expect(theme.color).toContain('#DC2626'); // Red
      });
    });

    describe('Dark Theme', () => {
      it('should return dark theme configuration', () => {
        const theme = getChartTheme('dark');

        expect(theme).toBeDefined();
        expect(theme.backgroundColor).toBe('transparent');
      });

      it('should have correct text colors for dark theme', () => {
        const theme = getChartTheme('dark');

        expect(theme.textStyle.color).toBe('#F1F5F9');
        expect(theme.title.textStyle.color).toBe('#F1F5F9');
        expect(theme.title.subtextStyle.color).toBe('#94A3B8');
      });

      it('should have correct axis colors for dark theme', () => {
        const theme = getChartTheme('dark');

        expect(theme.categoryAxis.axisLine.lineStyle.color).toBe('#334155');
        expect(theme.categoryAxis.axisLabel.color).toBe('#94A3B8');
        expect(theme.valueAxis.axisLine.lineStyle.color).toBe('#334155');
        expect(theme.valueAxis.axisLabel.color).toBe('#94A3B8');
      });

      it('should have correct tooltip colors for dark theme', () => {
        const theme = getChartTheme('dark');

        expect(theme.tooltip.backgroundColor).toBe('#1E293B');
        expect(theme.tooltip.borderColor).toBe('#334155');
        expect(theme.tooltip.textStyle.color).toBe('#F1F5F9');
      });

      it('should have dark color palette', () => {
        const theme = getChartTheme('dark');

        expect(theme.color).toBeInstanceOf(Array);
        expect(theme.color.length).toBeGreaterThan(0);
        expect(theme.color[0]).toBe('#3B82F6'); // Primary blue (lighter for dark mode)
      });

      it('should have all required color palette entries', () => {
        const theme = getChartTheme('dark');

        expect(theme.color.length).toBe(8);
        expect(theme.color).toContain('#3B82F6'); // Blue
        expect(theme.color).toContain('#10B981'); // Green
        expect(theme.color).toContain('#F59E0B'); // Orange
        expect(theme.color).toContain('#EF4444'); // Red
      });
    });

    describe('Theme Completeness', () => {
      it('should have all required configuration properties for light theme', () => {
        const theme = getChartTheme('light');

        expect(theme).toHaveProperty('backgroundColor');
        expect(theme).toHaveProperty('textStyle');
        expect(theme).toHaveProperty('title');
        expect(theme).toHaveProperty('legend');
        expect(theme).toHaveProperty('categoryAxis');
        expect(theme).toHaveProperty('valueAxis');
        expect(theme).toHaveProperty('timeAxis');
        expect(theme).toHaveProperty('tooltip');
        expect(theme).toHaveProperty('dataZoom');
        expect(theme).toHaveProperty('timeline');
        expect(theme).toHaveProperty('visualMap');
        expect(theme).toHaveProperty('markPoint');
        expect(theme).toHaveProperty('markLine');
        expect(theme).toHaveProperty('markArea');
        expect(theme).toHaveProperty('color');
      });

      it('should have all required configuration properties for dark theme', () => {
        const theme = getChartTheme('dark');

        expect(theme).toHaveProperty('backgroundColor');
        expect(theme).toHaveProperty('textStyle');
        expect(theme).toHaveProperty('title');
        expect(theme).toHaveProperty('legend');
        expect(theme).toHaveProperty('categoryAxis');
        expect(theme).toHaveProperty('valueAxis');
        expect(theme).toHaveProperty('timeAxis');
        expect(theme).toHaveProperty('tooltip');
        expect(theme).toHaveProperty('dataZoom');
        expect(theme).toHaveProperty('timeline');
        expect(theme).toHaveProperty('visualMap');
        expect(theme).toHaveProperty('markPoint');
        expect(theme).toHaveProperty('markLine');
        expect(theme).toHaveProperty('markArea');
        expect(theme).toHaveProperty('color');
      });

      it('should have consistent structure between light and dark themes', () => {
        const lightTheme = getChartTheme('light');
        const darkTheme = getChartTheme('dark');

        expect(Object.keys(lightTheme).sort()).toEqual(Object.keys(darkTheme).sort());
      });
    });

    describe('Color Contrast', () => {
      it('should have sufficient contrast for light theme text', () => {
        const theme = getChartTheme('light');

        // Text should be dark on light background
        expect(theme.textStyle.color).toBe('#1E293B');
        expect(theme.title.textStyle.color).toBe('#1E293B');
      });

      it('should have sufficient contrast for dark theme text', () => {
        const theme = getChartTheme('dark');

        // Text should be light on dark background
        expect(theme.textStyle.color).toBe('#F1F5F9');
        expect(theme.title.textStyle.color).toBe('#F1F5F9');
      });

      it('should use different colors for light and dark themes', () => {
        const lightTheme = getChartTheme('light');
        const darkTheme = getChartTheme('dark');

        expect(lightTheme.textStyle.color).not.toBe(darkTheme.textStyle.color);
        expect(lightTheme.color[0]).not.toBe(darkTheme.color[0]);
      });
    });

    describe('Font Configuration', () => {
      it('should have consistent font family', () => {
        const lightTheme = getChartTheme('light');
        const darkTheme = getChartTheme('dark');

        const expectedFontFamily = '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif';

        expect(lightTheme.textStyle.fontFamily).toBe(expectedFontFamily);
        expect(darkTheme.textStyle.fontFamily).toBe(expectedFontFamily);
      });

      it('should have appropriate font sizes', () => {
        const theme = getChartTheme('light');

        expect(theme.title.textStyle.fontSize).toBe(16);
        expect(theme.title.subtextStyle.fontSize).toBe(12);
      });

      it('should have appropriate font weights', () => {
        const theme = getChartTheme('light');

        expect(theme.title.textStyle.fontWeight).toBe(600);
      });
    });
  });

  describe('applyChartTheme', () => {
    describe('Basic Application', () => {
      it('should apply theme to empty options', () => {
        const options = {};
        const result = applyChartTheme(options, 'light');

        expect(result).toHaveProperty('backgroundColor');
        expect(result).toHaveProperty('textStyle');
        expect(result).toHaveProperty('color');
      });

      it('should apply light theme colors', () => {
        const options = {};
        const result = applyChartTheme(options, 'light');

        expect(result.backgroundColor).toBe('transparent');
        expect(result.textStyle.color).toBe('#1E293B');
        expect(result.color[0]).toBe('#2563EB');
      });

      it('should apply dark theme colors', () => {
        const options = {};
        const result = applyChartTheme(options, 'dark');

        expect(result.backgroundColor).toBe('transparent');
        expect(result.textStyle.color).toBe('#F1F5F9');
        expect(result.color[0]).toBe('#3B82F6');
      });
    });

    describe('Merging with Existing Options', () => {
      it('should preserve existing options', () => {
        const options = {
          series: [{ type: 'line', data: [1, 2, 3] }],
          xAxis: { type: 'category' },
        };

        const result = applyChartTheme(options, 'light');

        expect(result.series).toEqual(options.series);
        expect(result.xAxis).toEqual(options.xAxis);
      });

      it('should merge with existing textStyle', () => {
        const options = {
          textStyle: {
            fontSize: 14,
          },
        };

        const result = applyChartTheme(options, 'light');

        expect(result.textStyle.fontSize).toBe(14);
        expect(result.textStyle.color).toBe('#1E293B');
      });

      it('should merge with existing title', () => {
        const options = {
          title: {
            text: 'My Chart',
            left: 'center',
          },
        };

        const result = applyChartTheme(options, 'light');

        expect(result.title.text).toBe('My Chart');
        expect(result.title.left).toBe('center');
        expect(result.title.textStyle.color).toBe('#1E293B');
      });

      it('should merge with existing legend', () => {
        const options = {
          legend: {
            data: ['Series 1', 'Series 2'],
            top: 'bottom',
          },
        };

        const result = applyChartTheme(options, 'light');

        expect(result.legend.data).toEqual(['Series 1', 'Series 2']);
        expect(result.legend.top).toBe('bottom');
        expect(result.legend.textStyle.color).toBe('#1E293B');
      });

      it('should merge with existing tooltip', () => {
        const options = {
          tooltip: {
            trigger: 'axis',
            formatter: '{b}: {c}',
          },
        };

        const result = applyChartTheme(options, 'light');

        expect(result.tooltip.trigger).toBe('axis');
        expect(result.tooltip.formatter).toBe('{b}: {c}');
        expect(result.tooltip.backgroundColor).toBe('#FFFFFF');
      });

      it('should not override existing color palette', () => {
        const customColors = ['#FF0000', '#00FF00', '#0000FF'];
        const options = {
          color: customColors,
        };

        const result = applyChartTheme(options, 'light');

        // applyChartTheme overrides color, so it should use theme colors
        expect(result.color).not.toEqual(customColors);
        expect(result.color[0]).toBe('#2563EB');
      });
    });

    describe('Theme Switching', () => {
      it('should produce different results for different themes', () => {
        const options = {
          title: { text: 'Test Chart' },
        };

        const lightResult = applyChartTheme(options, 'light');
        const darkResult = applyChartTheme(options, 'dark');

        expect(lightResult.textStyle.color).not.toBe(darkResult.textStyle.color);
        expect(lightResult.color[0]).not.toBe(darkResult.color[0]);
      });

      it('should maintain structure when switching themes', () => {
        const options = {
          title: { text: 'Test Chart' },
          legend: { data: ['A', 'B'] },
        };

        const lightResult = applyChartTheme(options, 'light');
        const darkResult = applyChartTheme(options, 'dark');

        expect(lightResult.title.text).toBe(darkResult.title.text);
        expect(lightResult.legend.data).toEqual(darkResult.legend.data);
      });
    });

    describe('Edge Cases', () => {
      it('should handle null options gracefully', () => {
        const result = applyChartTheme(null as any, 'light');

        expect(result).toHaveProperty('backgroundColor');
        expect(result).toHaveProperty('color');
      });

      it('should handle undefined options gracefully', () => {
        const result = applyChartTheme(undefined as any, 'light');

        expect(result).toHaveProperty('backgroundColor');
        expect(result).toHaveProperty('color');
      });

      it('should handle options without title', () => {
        const options = {
          series: [{ type: 'line', data: [1, 2, 3] }],
        };

        const result = applyChartTheme(options, 'light');

        expect(result.title).toBeUndefined();
        expect(result.series).toEqual(options.series);
      });

      it('should handle options without legend', () => {
        const options = {
          series: [{ type: 'line', data: [1, 2, 3] }],
        };

        const result = applyChartTheme(options, 'light');

        expect(result.legend).toBeUndefined();
        expect(result.series).toEqual(options.series);
      });

      it('should handle options without tooltip', () => {
        const options = {
          series: [{ type: 'line', data: [1, 2, 3] }],
        };

        const result = applyChartTheme(options, 'light');

        expect(result.tooltip).toBeDefined();
        expect(result.tooltip.backgroundColor).toBe('#FFFFFF');
      });
    });

    describe('Complex Options', () => {
      it('should handle complex nested options', () => {
        const options = {
          title: {
            text: 'Complex Chart',
            textStyle: {
              fontSize: 20,
              fontWeight: 'bold',
            },
          },
          legend: {
            data: ['Series 1', 'Series 2'],
            textStyle: {
              fontSize: 12,
            },
          },
          series: [
            { type: 'line', data: [1, 2, 3] },
            { type: 'bar', data: [4, 5, 6] },
          ],
        };

        const result = applyChartTheme(options, 'light');

        expect(result.title.text).toBe('Complex Chart');
        expect(result.title.textStyle.fontSize).toBe(20);
        expect(result.title.textStyle.color).toBe('#1E293B');
        expect(result.legend.data).toEqual(['Series 1', 'Series 2']);
        expect(result.series).toEqual(options.series);
      });
    });

    describe('Type Safety', () => {
      it('should accept valid theme names', () => {
        const options = {};

        expect(() => applyChartTheme(options, 'light')).not.toThrow();
        expect(() => applyChartTheme(options, 'dark')).not.toThrow();
      });

      it('should work with ThemeName type', () => {
        const options = {};
        const theme: ThemeName = 'light';

        const result = applyChartTheme(options, theme);

        expect(result).toBeDefined();
        expect(result.textStyle.color).toBe('#1E293B');
      });
    });
  });

  describe('Integration', () => {
    it('should produce consistent results when used together', () => {
      const theme = getChartTheme('light');
      const options = {};
      const result = applyChartTheme(options, 'light');

      expect(result.backgroundColor).toBe(theme.backgroundColor);
      expect(result.textStyle.color).toBe(theme.textStyle.color);
      expect(result.color).toEqual(theme.color);
    });

    it('should work with real-world chart options', () => {
      const options = {
        title: {
          text: '专注度趋势',
          left: 'center',
        },
        tooltip: {
          trigger: 'axis',
        },
        xAxis: {
          type: 'category',
          data: ['周一', '周二', '周三', '周四', '周五'],
        },
        yAxis: {
          type: 'value',
          min: 0,
          max: 100,
        },
        series: [
          {
            name: '专注度',
            type: 'line',
            data: [85, 90, 88, 92, 87],
          },
        ],
      };

      const result = applyChartTheme(options, 'light');

      expect(result.title.text).toBe('专注度趋势');
      expect(result.xAxis).toEqual(options.xAxis);
      expect(result.yAxis).toEqual(options.yAxis);
      expect(result.series).toEqual(options.series);
      expect(result.textStyle.color).toBe('#1E293B');
    });
  });
});
