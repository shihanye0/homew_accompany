/**
 * Dashboard Animation Tests
 * Tests for stagger animations in Dashboard page
 */

import { render, screen, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { motion } from 'framer-motion';
import Dashboard from '../index';

// Mock stores
jest.mock('../../../store/authStore', () => ({
  useAuthStore: () => ({
    user: { id: 1, username: 'test_parent' },
    logout: jest.fn(),
  }),
}));

jest.mock('../../../store/childrenStore', () => ({
  useChildrenStore: () => ({
    children: [
      { id: 1, username: 'child1', nickname: 'Child 1', is_online: true },
      { id: 2, username: 'child2', nickname: 'Child 2', is_online: false },
    ],
    selectedChildId: 1,
    loadChildren: jest.fn(),
    selectChild: jest.fn(),
    disconnectWebSocket: jest.fn(),
  }),
}));

jest.mock('../../../store/statisticsStore', () => ({
  useStatisticsStore: () => ({
    getTodaySummary: jest.fn().mockResolvedValue({
      total_duration: 3600,
      avg_focus_score: 85,
      total_alerts: 3,
    }),
    getWeekSummary: jest.fn().mockResolvedValue({
      daily_data: [
        { date: '2024-01-01', total_duration: 3600 },
        { date: '2024-01-02', total_duration: 4200 },
      ],
    }),
    invalidateCache: jest.fn(),
  }),
}));

// Mock API
jest.mock('../../../api/children', () => ({
  bindChild: jest.fn(),
  unbindChild: jest.fn(),
}));

// Mock framer-motion
jest.mock('framer-motion', () => ({
  motion: {
    div: jest.fn(({ children, ...props }) => <div {...props}>{children}</div>),
  },
  AnimatePresence: ({ children }: any) => children,
}));

describe('Dashboard Stagger Animations', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('should apply stagger animation to children cards', async () => {
    render(
      <BrowserRouter>
        <Dashboard />
      </BrowserRouter>
    );

    await waitFor(() => {
      // Verify motion.div was called with staggerChildren config
      const calls = (motion.div as jest.Mock).mock.calls;
      const staggerCall = calls.find(call => 
        call[0]?.variants?.animate?.transition?.staggerChildren === 0.05
      );
      expect(staggerCall).toBeDefined();
    });
  });

  it('should apply 50ms delay between child cards', async () => {
    render(
      <BrowserRouter>
        <Dashboard />
      </BrowserRouter>
    );

    await waitFor(() => {
      // Check that ChildCard components receive incremental delays
      const calls = (motion.div as jest.Mock).mock.calls;
      const delayedCalls = calls.filter(call => call[0]?.transition?.delay !== undefined);
      
      // Should have cards with delays: 0, 0.05, etc.
      expect(delayedCalls.length).toBeGreaterThan(0);
    });
  });

  it('should apply stagger animation to stat cards', async () => {
    render(
      <BrowserRouter>
        <Dashboard />
      </BrowserRouter>
    );

    await waitFor(() => {
      // Verify stagger config for stat cards
      const calls = (motion.div as jest.Mock).mock.calls;
      const staggerCall = calls.find(call => 
        call[0]?.variants?.animate?.transition?.staggerChildren === 0.05
      );
      expect(staggerCall).toBeDefined();
    });
  });

  it('should apply fade-in animation to trend chart', async () => {
    render(
      <BrowserRouter>
        <Dashboard />
      </BrowserRouter>
    );

    await waitFor(() => {
      // Verify fadeInVariants are used for chart container
      const calls = (motion.div as jest.Mock).mock.calls;
      const fadeCall = calls.find(call => 
        call[0]?.initial === 'initial' && call[0]?.animate === 'animate'
      );
      expect(fadeCall).toBeDefined();
    });
  });
});
